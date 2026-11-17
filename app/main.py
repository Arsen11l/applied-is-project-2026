from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.router import api_router
from app.database import create_db_and_tables


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield


app = FastAPI(title="Учёт товаров на складе", lifespan=lifespan)
app.include_router(api_router, prefix="/api")


@app.get("/")
def root():
    return {"message": "Система учёта товаров на складе"}
