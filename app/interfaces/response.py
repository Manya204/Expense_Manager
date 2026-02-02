
from pydantic import BaseModel
from typing import Any, Optional


class SuccessResponse(BaseModel):
    message: str
    data: Optional[Any] = None

    class Config:
        from_attributes = True


class ErrorDetail(BaseModel):
    detail: str
    code: Optional[str] = None

    class Config:
        from_attributes = True


class ActionResponse(BaseModel):
    message: str
    data: dict

    class Config:
        from_attributes = True
