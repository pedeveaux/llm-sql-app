import os
from psycopg2.extras import RealDictCursor
from app.utils import logger
import psycopg2


def get_db_connection() -> psycopg2.extensions.connection:
    """Establish a database connection."""
    conn = psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "db"),
        user=os.getenv("POSTGRES_USER", "user"),
        password=os.getenv("POSTGRES_PASSWORD", "password"),
        dbname=os.getenv("POSTGRES_DB", "mydb"),
        port=os.getenv("POSTGRES_PORT", 5432),
    )
    with conn.cursor() as cur:
        cur.execute("SET search_path TO widgets;")
    return conn


class DatabaseService:
    def __init__(self):
        pass

    def execute_query(self, sql: str) -> list[dict]:
        """Execute a SQL query and return the results as a list of
        dictionaries."""
        try:
            with get_db_connection().cursor(cursor_factory=RealDictCursor) as cur:
                logger.info(f"Executing SQL: {sql}")
                cur.execute(sql)
                return cur.fetchall()
        except psycopg2.Error as e:
            logger.error(f"SQL execution error: {e}")
            raise ValueError(f"SQL execution error: {e}")
        finally:
            if cur:
                cur.close()
            if get_db_connection():
                get_db_connection().close()
