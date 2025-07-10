from fastapi import APIRouter, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from app.services.llm_service import LLMService
from app.services.db_service import DatabaseService
from app.utils import logger


templates = Jinja2Templates(directory="app/templates")
router = APIRouter()
llm = LLMService()
db = DatabaseService()


@router.post("/ask", response_class=HTMLResponse)
async def ask_question(request: Request, question: str = Form(...)):
    sql = llm.generate_sql(f"Translate this question to SQL: {question}")
    logger.info(f"Generated SQL for question '{question}': {sql}")
    try:
        results = db.execute_query(sql)
        return templates.TemplateResponse(
            "results.html",
            {
                "request": request,
                "question": question,
                "sql": sql,
                "results": results,
            },
        )
    except Exception as e:
        logger.error(f"SQL execution error: {e}")
        return templates.TemplateResponse(
            "resuilts.html",
            {
                "request": request,
                "question": question,
                "sql": sql,
                "results": [],
                "error": str(e),
            },
        )
