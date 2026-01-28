from pydantic import BaseModel, Field
from datetime import date
from enum import Enum

class SplitType(str, Enum):
    equal = "equal"
    percentage = "percentage"
    custom = "custom"

class AddExpenseRequest(BaseModel):
    group_id: int 
    paid_by: int 
    description: str | None 
    amount: float = Field(..., gt=0)
    split_type: SplitType 
    expense_date: date 
