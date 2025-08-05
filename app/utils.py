import os
import json
from dotenv import load_dotenv
from loguru import logger
import markdown
from markupsafe import Markup
from pygments import highlight
from pygments.lexers.sql import SqlLexer
from pygments.formatters import HtmlFormatter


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


def format_markdown_response(markdown_text: str) -> str:
    # Convert Markdown to HTML
    html = markdown.markdown(
        text=markdown_text.strip(),
        output_format="xhtml",
        extensions=["fenced_code", "tables", "nl2br", "sane_lists"],
    )

    wrapped_html = f"{html}"

    return Markup(wrapped_html)


def format_query_results_as_table(results: list[dict]) -> str:
    if not results:
        return "<p>No results found.</p>"

    headers = results[0].keys()
    table_html = "<table class='query-table'>"

    # Table headers
    table_html += "<thead><tr>"
    for header in headers:
        table_html += f"<th>{header.replace('_', ' ').title()}</th>"
    table_html += "</tr></thead><tbody>"

    # Table rows
    for row in results:
        table_html += "<tr>"
        for value in row.values():
            table_html += f"<td>{value}</td>"
        table_html += "</tr>"

    table_html += "</tbody></table>"
    return Markup(table_html)


def highlight_sql(sql: str) -> str:
    """Generates syntax highlighted SQL code. Highlighting is implemented via CSS
      classes.

    Args:
        sql (str): SQL string to highlight

    Returns:
        str: HTML string with highlighted SQL code and CSS classes
    """
    formatter = HtmlFormatter(nowrap=True)
    return f"<pre class='highlight'><code>{highlight(sql, SqlLexer(), formatter)}</code></pre>" # noqa: E501
