from sqlalchemy.orm import Session
from app.models.expense_split import ExpenseSplit


def add_expense_split(db: Session, expense_id: int, user_id: int, amount_owed: float):
    split = ExpenseSplit(
        expense_id=expense_id, user_id=user_id, amount_owed=amount_owed
    )
    db.add(split)
    db.commit()
    db.refresh(split)
    return split
