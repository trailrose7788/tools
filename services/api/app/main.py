from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.adapters.http.assistant import router as assistant_router
from app.adapters.http.health import router as health_router
from app.adapters.http.knowledge import router as knowledge_router
from app.adapters.http.records import router as records_router
from app.adapters.http.sessions import router as sessions_router
from app.adapters.http.transcription import router as transcription_router
from app.adapters.persistence.migrations import SqliteMigrationRunner
from app.config import get_settings
from app.observability import request_logging_middleware

settings = get_settings()


@asynccontextmanager
async def lifespan(_: FastAPI):
    SqliteMigrationRunner(settings.database_url).run()
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.api_version,
    description="Local-first API for live lecture assistance.",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["x-content-type-options"] = "nosniff"
    response.headers["x-frame-options"] = "DENY"
    response.headers["referrer-policy"] = "no-referrer"
    response.headers["cache-control"] = "no-store"
    return response


app.middleware("http")(request_logging_middleware)
app.include_router(health_router, prefix="/api/v1")
app.include_router(transcription_router, prefix="/api/v1")
app.include_router(records_router, prefix="/api/v1")
app.include_router(assistant_router, prefix="/api/v1")
app.include_router(knowledge_router, prefix="/api/v1")
app.include_router(sessions_router, prefix="/api/v1")


@app.exception_handler(HTTPException)
async def http_exception_handler(_: Request, exc: HTTPException) -> JSONResponse:
    detail = (
        exc.detail
        if isinstance(exc.detail, dict)
        else {
            "code": "HTTP_ERROR",
            "message": str(exc.detail),
        }
    )
    return JSONResponse(status_code=exc.status_code, content={"error": detail})


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_: Request, exc: RequestValidationError) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Request validation failed.",
                "details": exc.errors(),
            }
        },
    )
