from sqlalchemy.orm import Session
from app.models.expense import Expense
from app.models.expense_split import ExpenseSplit


def create_expense(
    db: Session,
    group_id: int,
    paid_by: int,
    description: str,
    amount: float,
    split_type: str,
    expense_date,
):
    expense = Expense(
        group_id=group_id,
        paid_by=paid_by,
        description=description,
        amount=amount,
        split_type=split_type,
        expense_date=expense_date,
    )
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


def get_expense_by_id(db: Session, expense_id: int) -> Expense | None:
    return db.query(Expense).filter(Expense.id == expense_id).first()


def get_expenses_by_group(db: Session, group_id: int):
    return db.query(Expense).filter(Expense.group_id == group_id).all()


def get_expense_splits(db: Session, expense_id: int):
    return db.query(ExpenseSplit).filter(ExpenseSplit.expense_id == expense_id).all()


def delete_expense(db: Session, expense_id: int):
    db.query(ExpenseSplit).filter(ExpenseSplit.expense_id == expense_id).delete()
    db.query(Expense).filter(Expense.id == expense_id).delete()
    db.commit()
