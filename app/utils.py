import os
import re
import json
import psycopg2
from dotenv import load_dotenv
from loguru import logger

# Remove default handler to avoid duplicate logs
logger.remove()


def pretty_json_sink(message):
    record = message.record
    filtered = {
        "time": str(record["time"]),
        "level": record["level"].name,
        "message": record["message"],
        "file": record["file"].name,
        "line": record["line"],
        "extra": record["extra"],
    }
    print(json.dumps(filtered, indent=2, default=str))


logger.add(
    pretty_json_sink,
    level=os.getenv("LOG_LEVEL", "INFO"),
    serialize=False,  # We'll handle serialization ourselves
)

load_dotenv()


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
    except psycopg2.Error as e:
        logger.error(f"SQL execution error: {e}")
        raise ValueError(f"SQL execution error: {e}")
    finally:
        if own_conn:
            conn.close()


def sanitize_sql_response(response: str) -> str:
    """
    Extracts and returns the clean SQL query from an LLM response.
    Removes markdown formatting, comments, and non-SQL text.
    """
    response = response.strip()

    # If response is wrapped in triple backticks, extract content
    if "```sql" in response:
        response = re.split(r"```sql", response, flags=re.IGNORECASE)[1]
        response = re.split(r"```", response)[0].strip()
    elif "```" in response:
        response = re.split(r"```", response)[1].strip()

    # Remove leading markdown-style annotations or comments
    lines = response.splitlines()
    cleaned_lines = []
    for line in lines:
        line = line.strip()
        if line.startswith("--") or line.startswith("#") or line.startswith("/*"):
            continue  # skip comments
        if line.startswith("**") or line.startswith("*"):
            continue  # skip markdown
        cleaned_lines.append(line)

    sanitized = "\n".join(cleaned_lines).strip()

    # Optionally, ensure it starts with SELECT
    if not sanitized.lower().startswith("select"):
        raise ValueError("Sanitized SQL does not appear to be a valid SELECT query.")

    return sanitized
