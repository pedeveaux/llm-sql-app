import sqlparse
from fastapi import APIRouter, Form, Request
from fastapi.templating import Jinja2Templates
from sse_starlette.sse import EventSourceResponse
from app.services.db_service import DatabaseService
from app.services.llm_service import LLMService

from app.utils import (
    format_markdown_response,
    format_query_results_as_table,
    highlight_sql,
)

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.post("/query")
async def query_html(request: Request, question: str = Form(...)):
    return templates.TemplateResponse(
        "query.html", {"request": request, "question": question}
    )


@router.get("/query/stream")
async def query_stream(question: str):
    llm = LLMService()
    db = DatabaseService()

    async def event_generator(question: str):
        # 1️⃣ Generating SQL
        yield {"event": "stage", "data": "Generating SQL…"}
        sql = llm.generate_sql(question)
        formatted = sqlparse.format(
            sql,
            reindent=True,
            keyword_case="upper",
        )

        formatted = highlight_sql(formatted)
        yield {
            "event": "sql",
            "data": f"<h3>SQL Query:</h3>\n{formatted}",
        }

        # 2️⃣ Executing query
        yield {"event": "stage", "data": "Executing query…"}

        rows = db.execute_query(sql)

        table_html = format_query_results_as_table(rows)
        yield {"event": "results", "data": f"<h3>Query Results:</h3>\n{table_html}"}

        # 3️⃣ Analyzing results
        yield {"event": "stage", "data": "Analyzing results…"}

        raw_analysis = llm.analyze_results(question=question, sql=sql, results=rows)
        analysis = format_markdown_response(raw_analysis)
        yield {"event": "analysis", "data": f"<h3>Analysis:</h3>\n{analysis}"}

        # 4️⃣ Done
        yield {"event": "stage", "data": "Done!"}
        yield {"event": "done", "data": ""}
        # After yielding all events, we can close the connection

    return EventSourceResponse(event_generator(question))
