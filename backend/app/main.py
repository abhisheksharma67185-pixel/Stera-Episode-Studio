from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api import health, jobs, recordings, results
from app.core.config import settings
from app.core.logging import setup_logging
from app.db.database import Base, engine
from app.utils.paths import ensure_directories

setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_directories()
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(health.router, prefix=settings.api_prefix)
app.include_router(recordings.router, prefix=settings.api_prefix)
app.include_router(jobs.router, prefix=settings.api_prefix)
app.include_router(results.router, prefix=settings.api_prefix)

app.mount(
    "/artifacts/episodes",
    StaticFiles(directory=settings.resolve_path(settings.episodes_dir), check_dir=False),
    name="episode-artifacts",
)


@app.get("/")
def root():
    return {"message": "Stera Episode Studio API is running"}
