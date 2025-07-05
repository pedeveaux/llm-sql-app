import openai
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

openai.api_key = os.getenv("OPENAI_API_KEY")


def get_db_connection() -> psycopg2.extensions.connection:
    """Establish a database connection."""
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "db"),
        user=os.getenv("POSTGRES_USER", "user"),
        password=os.getenv("POSTGRES_PASSWORD", "password"),
        dbname=os.getenv("POSTGRES_DB", "mydb"),
        port=os.getenv("POSTGRES_PORT", 5432),
    )


def generate_sql(question: str) -> str:
    prompt = f"Write a safe read-only SQL query to answer: '{question}'"
    response = openai.ChatCompletion.create(
        model="gpt-4", messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content.strip()


def query_db(
    sql: str,
    conn: psycopg2.extensions.connection = None,
) -> list[dict]:
    own_conn = False
    if conn is None:
        conn = get_db_connection()
        own_conn = True
    try:
        with conn.cursor() as cur:
            cur.execute(sql)
            rows = cur.fetchall()
            colnames = [desc[0] for desc in cur.description]
        return [dict(zip(colnames, row)) for row in rows]
    finally:
        if own_conn:
            conn.close()
