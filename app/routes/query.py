from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from app.utils import logger
from app.services.llm_service import LLMService
from app.services.db_service import DatabaseService
import sqlparse

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.post("/query", response_class=HTMLResponse)
async def query(request: Request, question: str = Form(...)):
    llm = LLMService()
    db = DatabaseService()
    sql = llm.generate_sql(question)
    formatted_sql = sqlparse.format(
        sql=sql,
        reindent=True,
        keyword_case="upper",
    )
    logger.info(f"Generated SQL for question '{question}': {sql}")
    results = db.execute_query(sql)
    return templates.TemplateResponse(
        "results.html",
        {
            "request": request,
            "question": question,
            "sql": formatted_sql,
            "results": results,
        },
    )
