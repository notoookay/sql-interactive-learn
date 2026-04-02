from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.database import db
from app.exercises import load_exercises
from app.routes.api import router as api_router
from app.routes.pages import router as pages_router

BASE_DIR = Path(__file__).resolve().parent.parent


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.reset()
    load_exercises(BASE_DIR / "exercises")
    yield


app = FastAPI(title="SQL Interactive Learn", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
app.include_router(api_router)
app.include_router(pages_router)
