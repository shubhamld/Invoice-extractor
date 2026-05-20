import asyncio
import io
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, Request
from app.agent.agent import extract_invoice
from app.schema.invoice import Invoice
from app.logger import logger
from app.db.repositories.invoice_repo import save_invoice
from app.config import settings
from app.api.limiter import limiter
from app.api.deps import verify_session
from app.schema.error_response import ErrorResponse
import pdf2image  # type: ignore[import-untyped]


extract_router = APIRouter(prefix="/invoice")
MAX_FILE_SIZE = float(settings.max_file_size) * 1024 * 1024

def pdf_to_image(pdf_bytes: bytes) -> bytes:
    images = pdf2image.convert_from_bytes(
        pdf_bytes,
        first_page=1, 
        last_page=1,
        poppler_path=settings.poppler_path
    )
    img = images[0]
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    return buffer.getvalue()



@extract_router.post("/extract", response_model=Invoice, responses={
    401: {"model": ErrorResponse, "description": "Unauthorized"},
    413: {"model": ErrorResponse, "description": "File sent is too large"},
    422: {"model": ErrorResponse, "description": "Validation error"},
    429: {"model": ErrorResponse, "description": "Rate limit exceeded"},
    500: {"model": ErrorResponse, "description": "Internal server error"},
})
@limiter.limit(settings.rate_limit)
async def extract(request: Request, file: UploadFile = File(...), user_id: str = Depends(verify_session)):
    logger.info(f"Extraction begins for file: {file.filename}, user: {user_id}")

    if file.size and file.size > MAX_FILE_SIZE:
        logger.error(f"File size exceeded: {file.size}, request: {request}")
        raise HTTPException(status_code=413, detail=f"File too large. Maximum file size supported is: {settings.max_file_size} MB")

    contents = await file.read()

    if file.content_type == "application/pdf":
        try:
            contents = pdf_to_image(contents)
        except Exception as e:
            logger.error(f"Unexpected error while converting pdf to image {e}")
            raise HTTPException(status_code=400, detail=f"Failed to convert PDF")

    elif not (file.content_type and file.content_type.startswith("image/")):
        logger.error(f"Unsupported file type, not a pdf or image")
        raise HTTPException(status_code=400, detail="Bad request, only image or pdf is accepted")
    
    result = await extract_invoice(contents)
    await asyncio.to_thread(save_invoice, result.model_dump())
    logger.info(f"Invoice extraction completed")
    return result

