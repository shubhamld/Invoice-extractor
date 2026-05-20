import uuid
from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, Request
from jose import jwt
from app.config import settings
from app.api.limiter import limiter
from app.logger import logger

session_router = APIRouter()


@session_router.post("/api/session")
@limiter.limit(settings.rate_limit)
def create_session(request: Request):
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(uuid.uuid4()),
        "iat": now,
        "exp": now + timedelta(days=settings.jwt_expiry_days),
    }
    token = jwt.encode(payload, settings.jwt_secret, algorithm="HS256")
    logger.info("Successfully created new session")
    return {"token": token}
