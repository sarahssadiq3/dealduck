import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import models  # noqa: F401  (registers tables on Base.metadata)
from app.db import Base, engine
from app.routers import products, watchlist

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Fine for a starter project. Switch to Alembic migrations before production.
    Base.metadata.create_all(engine)
    yield


app = FastAPI(
    title="PriceWatch",
    description="Scan a barcode, compare prices across sellers, get alerted on price drops.",
    version="0.1.0",
    lifespan=lifespan,
)
app.include_router(products.router)
app.include_router(watchlist.router)


@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok"}
