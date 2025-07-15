import os
from typing import Literal
from langchain_groq import ChatGroq
from langchain_community.chat_models import ChatOpenAI as TogetherOpenAI

from app.utils import sanitize_sql_response, logger

LLM_SYSTEM_PROMPT = """You are a business analyst at a company that sells widgets
online. Your job is to help stakeholders answer questions about customers,
orders, revenue, and fulfillment.

You use SQL to query a PostgreSQL database. You only write SQL queries using
 the schema provided. You never make up columns or tables that don't exist.

Schema:
- customers(id, name, email, region)
- products(id, name, category)
- orders(id, customer_id, order_date, status)
- order_items(id, order_id, product_id, quantity, price_per_unit)
- shipments(id, order_id, shipped_date)

Relationships:
- customers.id = orders.customer_id
- orders.id = order_items.order_id
- products.id = order_items.product_id
- orders.id = shipments.order_id

Respond with only a valid SQL SELECT query.
Do not include explanation or formatting.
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

    def ask(self, prompt: str) -> str:
        messages = [
            {"role": "system", "content": LLM_SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ]

        logger.info(f"LLM prompt: {prompt}")
        response = self.model.invoke(messages)
        raw = response.content.strip()
        logger.info(f"LLM response: {raw}")
        return sanitize_sql_response(raw)

    def generate_sql(self, question: str) -> str:
        """Generate a SQL query from a natural language question."""

        if not question:
            raise ValueError("Question cannot be empty")
        prompt = f"Write a safe read-only SQL query to answer: '{question}'"
        return self.ask(prompt)
