from typing import Optional
from pydantic import BaseModel

class ErrorResponse(BaseModel):
    error: str
    request_id: Optional[str]= None