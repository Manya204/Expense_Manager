from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.repositories import expense_repo, group_repo, expense_split_repo
from app.services.split_type import SplitFactory


def split_expense(db: Session, expense_id: int, extra_params: dict = None):
    expense = expense_repo.get_expense_by_id(db, expense_id)
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")

    existing_splits = expense_repo.get_expense_splits(db, expense_id)
    if existing_splits:
        raise HTTPException(status_code=400, detail="Expense has already been split")

    members = group_repo.get_group_members(db, expense.group_id)
    if not members or len(members) < 2:
        raise HTTPException(status_code=400, detail="Cannot split with yourself")

    if extra_params and "selected_members" in extra_params:
        member_ids = extra_params["selected_members"]
    else:
        member_ids = [m.id for m in members]

    strategy = SplitFactory.get_split_type(expense.split_type)

    params = {**(extra_params or {}), "paid_by": expense.paid_by}
    splits = strategy.calculate(expense.amount, member_ids, params)

    results = []
    for user_id, amount_owed in splits.items():
        result = expense_split_repo.add_expense_split(
            db, expense.id, user_id, amount_owed
        )
        results.append(result)

    return results
