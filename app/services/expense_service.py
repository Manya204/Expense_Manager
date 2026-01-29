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

def get_group_expenses(db: Session, group_id: int):
    expenses = expense_repo.get_expenses_by_group(db, group_id)
    
    result = []
    for expense in expenses:
        expense_dict = {
            "id": expense.id,
            "description": expense.description,
            "amount": expense.amount,
            "paid_by": expense.paid_by,
            "split_type": expense.split_type,
            "expense_date": str(expense.expense_date) if expense.expense_date else None,
            "created_at": str(expense.created_at) if hasattr(expense, 'created_at') else None,
            "splits": []
        }
        
        splits = expense_repo.get_expense_splits(db, expense.id)
        for split in splits:
            expense_dict["splits"].append({
                "user_id": split.user_id,
                "amount_owed": split.amount_owed
            })
        
        result.append(expense_dict)
    
    return result