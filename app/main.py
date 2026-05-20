from contextlib import asynccontextmanager
import uuid
from collections.abc import Awaitable, Callable
from fastapi import FastAPI, HTTPException, Request
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from slowapi import _rate_limit_exceeded_handler  # type: ignore[import-untyped]
from slowapi.errors import RateLimitExceeded  # type: ignore[import-untyped]
from app.api.routes.extract import extract_router
from app.api.routes.session import session_router
from app.api.routes.health import health_router
from app.db.models.invoice_record import InvoiceRecord as _  # noqa: F401
from app.db.database import init_db
from app.api.limiter import limiter
from app.logger import logger
from app.schema.error_response import ErrorResponse
from app.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(lifespan=lifespan)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.include_router(extract_router)
app.include_router(session_router)
app.include_router(health_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def attach_request_id(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id
    response = await call_next(request)
    response.headers["x-request-id"] = request_id
    return response

async def http_exception_handler(request: Request, ex: StarletteHTTPException) -> JSONResponse:
    request_id = getattr(request.state, "request_id", "unknown")
    logger.error("HTTPException occurred", extra={"request_id": request_id, "error": str(ex)})
    return JSONResponse(
        status_code=ex.status_code,
        content=ErrorResponse(error=ex.detail, request_id=request_id).model_dump(),
    )

@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, ex: Exception) -> JSONResponse:
    request_id = getattr(request.state, "request_id", "unknown")
    logger.error("Unexpected error occurred", extra={"request_id": request_id, "error": str(ex)})
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(error="Internal server error", request_id=request_id).model_dump(),
    )

app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)