from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.db import init_db
from app.routes import api, pages

BASE_DIR = Path(__file__).resolve().parent


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Recipe Generator", lifespan=lifespan)
app.mount(
    f"{settings.base_path}/static",
    StaticFiles(directory=str(BASE_DIR / "static")),
    name="static",
)
app.include_router(pages.router, prefix=settings.base_path)
app.include_router(api.router, prefix=settings.base_path)
