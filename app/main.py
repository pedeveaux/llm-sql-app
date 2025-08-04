from fastapi import FastAPI

from app.routes.query import router as query_router
from app.routes.index import router as index_router

from fastapi.staticfiles import StaticFiles

app = FastAPI()
app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(index_router)
app.include_router(query_router)
