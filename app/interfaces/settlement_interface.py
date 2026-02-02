from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class SettlementCreate(BaseModel):
    group_id: int
    from_user_id: int
    to_user_id: int
    amount: float


class SettlementResponse(BaseModel):
    id: int
    group_id: int
    from_user_id: int
    to_user_id: int
    amount: float
    settled_at: Optional[datetime]

    class Config:
        from_attributes = True
