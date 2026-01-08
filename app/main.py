from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.routers import repos
from app.db import init_db
from app.exceptions import ExternalAPIException, RepoNotFoundException

from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield

app = FastAPI(
    title="GitHub Repo Analyzer",
    description="A REST API service to track GitHub repositories.",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(repos.router)

@app.exception_handler(ExternalAPIException)
async def external_api_exception_handler(request: Request, exc: ExternalAPIException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail},
    )

@app.exception_handler(RepoNotFoundException)
async def repo_not_found_exception_handler(request: Request, exc: RepoNotFoundException):
    return JSONResponse(
        status_code=404,
        content={"detail": exc.detail},
    )
