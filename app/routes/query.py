from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from app.utils import query_db, logger
from app.services.llm_service import LLMService


router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.post("/query", response_class=HTMLResponse)
async def query(request: Request, question: str = Form(...)):
    llm = LLMService()
    sql = llm.generate_sql(question)
    logger.info(f"Generated SQL for question '{question}': {sql}")
    results = query_db(sql)
    return templates.TemplateResponse(
        "results.html",
        {
            "request": request,
            "question": question,
            "sql": sql,
            "results": results,
        },
    )
