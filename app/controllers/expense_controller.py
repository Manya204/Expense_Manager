from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.interfaces.expense_interface import AddExpenseRequest, SplitType
from app.services import expense_service

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/{group_id}/add-expenses")
def add_expense(group_id: int, request: AddExpenseRequest, db: Session = Depends(get_db)):
    result = expense_service.add_expense(db, group_id, request.paid_by, request.description, request.amount, request.split_type, request.expense_date)
    if not result:
        raise HTTPException(status_code=400, detail="Failed to add expense")
    return result