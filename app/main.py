from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from app.utils import generate_sql, query_db

app = FastAPI()
templates = Jinja2Templates(directory="app/templates")


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/query", response_class=HTMLResponse)
async def query(request: Request, question: str = Form(...)):
    sql = generate_sql(question)
    results = query_db(sql)
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "question": question,
            "sql": sql,
            "results": results,
        },
    )
