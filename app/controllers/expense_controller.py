from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.interfaces.expense_interface import AddExpenseRequest
from app.interfaces.split_interface import SplitRequest
from app.services import expense_service
from app.services import expense_split_service

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/{group_id}/add-expenses")
def add_expense(
    group_id: int, request: AddExpenseRequest, db: Session = Depends(get_db)
):
    result = expense_service.add_expense(
        db,
        group_id,
        request.paid_by,
        request.description,
        request.amount,
        request.split_type,
        request.expense_date,
    )
    if not result:
        raise HTTPException(status_code=400, detail="Failed to add expense")
    return result


@router.post("/{expense_id}/split")
def split_expense(
    expense_id: int, request: SplitRequest, db: Session = Depends(get_db)
):
    try:
        results = expense_split_service.split_expense(
            db, expense_id, request.extra_params
        )
        return [
            {
                "expense_id": r.expense_id,
                "user_id": r.user_id,
                "amount_owed": r.amount_owed,
            }
            for r in results
        ]
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/group_details")
def get_group_expenses(groupId: int = Query(...), db: Session = Depends(get_db)):
    try:
        expenses = expense_service.get_group_expenses(db, groupId)
        return expenses
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{expense_id}/splits")
def get_expense_splits(expense_id: int, db: Session = Depends(get_db)):
    try:
        from app.repositories import expense_repo
        splits = expense_repo.get_expense_splits(db, expense_id)
        return [
            {
                "expense_id": s.expense_id,
                "user_id": s.user_id,
                "amount_owed": s.amount_owed
            }
            for s in splits
        ]
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

