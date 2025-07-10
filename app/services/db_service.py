import os
from psycopg2.extras import RealDictCursor
from psycopg2 import connect


class DatabaseService:
    def __init__(self):
        self.conn = connect(
            host=os.getenv("POSTGRES_HOST", "db"),
            user=os.getenv("LLM_DB_USER"),
            password=os.getenv("LLM_DB_PASSWORD"),
            dbname=os.getenv("POSTGRES_DB"),
            port=os.getenv("POSTGRES_PORT", 5432),
        )

    def execute_query(self, sql: str) -> list[dict]:
        """Execute a SQL query and return the results as a list of
        dictionaries."""
        with self.conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql)
            return cur.fetchall()
