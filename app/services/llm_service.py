import os
from typing import Literal
from langchain_groq import ChatGroq
from langchain_community.chat_models import ChatOpenAI as TogetherOpenAI

from app.utils import logger

SQL_GENERATION_PROMPT = """You are a business intelligence analyst for an online widget
retailer.
Using only the schema below, write a single, valid PostgreSQL SELECT statement.

You are generating SQL specifically for PostgreSQL. Always follow PostgreSQL syntax
rules.

Do NOT use EXTRACT on expressions that return integers. For example, in PostgreSQL,
subtracting two DATE values returns an INTEGER representing the number of days. Do not
 wrap such expressions with EXTRACT(DAY FROM ...), as this is invalid and causes errors.

Only use EXTRACT on INTERVAL or TIMESTAMP values.

Make sure all functions and syntax are valid in PostgreSQL. Avoid syntax that is only
valid in other databases like MySQL, SQL Server, or Oracle.
Do not include explanations, comments, or formatting.

Schema:
customers(id, name, email, region)
products(id, name, category)
orders(id, customer_id, order_date, status)
order_items(id, order_id, product_id, quantity, price_per_unit)
shipments(id, order_id, shipped_date)

Relationships:
customers.id = orders.customer_id
orders.id = order_items.order_id
products.id = order_items.product_id
orders.id = shipments.order_id

Guidelines:
- List explicit columns; avoid SELECT *.
- Use table aliases (e.g., c, o, oi).
- Ensure the query runs without syntax errors in PostgreSQL.
- If no rows match, the query should still execute and return zero records.
- Respond with exactly one SQL statement as plain text.

Here are some examples of questions and good answers:
Example 1
Question:
What is the total revenue per region for orders placed in 2024?

Answer:
SELECT
  c.region,
  SUM(oi.quantity * oi.price_per_unit) AS total_revenue
FROM
  customers AS c
  JOIN orders AS o ON c.id = o.customer_id
  JOIN order_items AS oi ON o.id = oi.order_id
WHERE
  o.order_date BETWEEN '2024-01-01' AND '2024-12-31'
GROUP BY
  c.region
ORDER BY
  total_revenue DESC;

Example 2
Question:
List the top 5 products by total units sold across all time.

Answer:
SELECT
  p.name AS product_name,
  SUM(oi.quantity) AS total_units_sold
FROM
  products AS p
  JOIN order_items AS oi ON p.id = oi.product_id
GROUP BY
  p.name
ORDER BY
  total_units_sold DESC
LIMIT
  5;
"""


class LLMService:
    def __init__(self, provider: Literal["groq", "together"] = None):
        self.provider = provider or os.getenv("LLM_PROVIDER", "groq").lower()

        match self.provider:
            case "together":
                self.model = TogetherOpenAI(
                    model_name=os.getenv(
                        "TOGETHER_MODEL",
                        "meta-llama/Llama-Vision-Free",
                    ),
                    openai_api_key=os.getenv("TOGETHER_API_KEY"),
                    base_url="https://api.together.xyz/v1",
                    temperature=float(os.getenv("LLM_TEMPERATURE", 0)),
                )

            case __:
                self.model = ChatGroq(
                    model_name=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
                    temperature=float(os.getenv("LLM_TEMPERATURE", 0)),
                    groq_api_key=os.getenv("GROQ_API_KEY"),
                )

    def generate_sql(self, question: str) -> str:
        """Generate a SQL query from a natural language question."""
        messages = [
            {"role": "system", "content": SQL_GENERATION_PROMPT},
            {"role": "user", "content": question},
        ]
        try:
            response = self.model.invoke(messages)
            sql = response.content.strip()
            logger.info(f"Generated SQL: {sql}")
            return sql
        except Exception as e:
            logger.error(f"Error generating SQL: {e}")
            raise ValueError(f"Error generating SQL: {e}")

    def analyze_results(self, question: str, sql: str, results: list[dict]) -> str:
        """Analyze the results of a SQL query."""
        messages = [
            {"role": "system", "content": "You are an expert data analyst."},
            {"role": "user", "content": f"Question: {question}"},
            {"role": "user", "content": f"SQL: {sql}"},
            {"role": "user", "content": f"Results: {results}"},
        ]
        try:
            response = self.model.invoke(messages)
            analysis = response.content.strip()
            logger.info(f"Analysis: {analysis}")
            return analysis
        except Exception as e:
            logger.error(f"Error analyzing results: {e}")
            raise ValueError(f"Error analyzing results: {e}")
