from fastapi import FastAPI
from app.routes import index, query, ask

app = FastAPI()

app.include_router(index.router)
app.include_router(query.router)
app.include_router(ask.router)
