from fastapi import FastAPI
from app.routes import index, query, ask


from fastapi.staticfiles import StaticFiles
app = FastAPI()
app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(index.router)
app.include_router(query.router)
app.include_router(ask.router)
