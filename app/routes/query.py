import json

import sqlparse
from fastapi import APIRouter, Form, Request
from fastapi.templating import Jinja2Templates
from sse_starlette.sse import EventSourceResponse
from app.services.db_service import DatabaseService
from app.services.llm_service import LLMService
from decimal import Decimal
from app.utils import format_markdown_response

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


def decimal_default(obj):
    if isinstance(obj, Decimal):
        return float(obj)
    raise TypeError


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
        yield {"event": "sql", "data": formatted}

        # 2️⃣ Executing query
        yield {"event": "stage", "data": "Executing query…"}
        rows = db.execute_query(sql)
        table_json = json.dumps(
            rows,
            default=decimal_default,
        )  # assume rows is JSON serializable
        yield {"event": "results", "data": table_json}

        # 3️⃣ Analyzing results
        yield {"event": "stage", "data": "Analyzing results…"}
        raw_analysis = llm.analyze_results(question=question, sql=sql, results=rows)
        analysis = format_markdown_response(raw_analysis)
        yield {"event": "analysis", "data": analysis}

        # 4️⃣ Done
        yield {"event": "done", "data": ""}
        # After yielding all events, we can close the connection

    # async def event_generator(question: str):

    #     yield {"event": "stage", "data": "Analyzing question..."}
    #     yield {"event": "sql", "data": "SELECT * FROM customers"}
    #     yield {"event": "results", "data": "Region-wise breakdown..."}
    #     yield {"event": "analysis", "data": "Final insights here."}
    #     yield {"event": "done", "data": ""}

    return EventSourceResponse(event_generator(question))
