from fastapi import APIRouter
from fastapi.responses import JSONResponse
from sqlalchemy import text
from app.config import settings
from app.db.database import SessionLocal
from app.schema.error_response import ErrorResponse

health_router = APIRouter(prefix="/health")


@health_router.get("/live")
async def liveness():
    return {"status": "ok"}


@health_router.get("/ready", responses={503: {"model": ErrorResponse, "description": "Service not ready"}})
async def readiness():
    db_ok = False
    db = SessionLocal()
    try:
        _ = db.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        pass
    finally:
        db.close()

    ready = db_ok
    return JSONResponse(
        content={"status": "ready" if ready else "not ready", "db": db_ok, "model": settings.model_name},
        status_code=200 if ready else 503,
    )
