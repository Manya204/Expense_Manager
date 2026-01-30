from sqlalchemy.orm import Session
from app.models.expense_split import ExpenseSplit
from app.models.expense import Expense
from typing import List


def get_group_expense_splits(db: Session, group_id: int) -> List[ExpenseSplit]:
    return (
        db.query(ExpenseSplit)
        .join(Expense, ExpenseSplit.expense_id == Expense.id)
        .filter(Expense.group_id == group_id)
        .all()
    )
