from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.repositories import expense_repo, group_repo


def add_expense(
    db: Session,
    group_id: int,
    paid_by: int,
    description: str,
    amount: float,
    split_type: str,
    expense_date,
):
    members = group_repo.get_group_members(db, group_id)
    print(members)
    if not members or len(members) < 2:
        raise HTTPException(status_code=400, detail="You cannot split with yourself")

    expense = expense_repo.create_expense(
        db=db,
        group_id=group_id,
        paid_by=paid_by,
        description=description,
        amount=amount,
        split_type=split_type,
        expense_date=expense_date,
    )
    return expense
