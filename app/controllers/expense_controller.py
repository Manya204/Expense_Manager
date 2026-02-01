from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
import logging
import asyncio
from app.db.session import SessionLocal
from app.interfaces.expense_interface import AddExpenseRequest
from app.interfaces.split_interface import SplitRequest
from app.services import expense_service
from app.services import expense_split_service
from app.services.notification_service import notify_group_members_internal

logger = logging.getLogger(__name__)
router = APIRouter()


def send_notifications_background(
    group_id: int, expense_description: str, paid_by_user_id: int
):
    try:
        print(f"[DEBUG] Starting background notification task for group_id={group_id}")
        logger.info(
            f"[BackgroundNotification] Starting background notification task for group_id={group_id}"
        )
        asyncio.run(
            notify_group_members_internal(
                group_id, expense_description, paid_by_user_id
            )
        )
        logger.info(
            f"[BackgroundNotification] Completed background notification task for group_id={group_id}"
        )
    except Exception as e:
        print(f"[DEBUG] Error in background notification: {str(e)}")
        logger.error(
            f"[BackgroundNotification] Error in background notification task: {str(e)}"
        )


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/{group_id}/add-expenses")
def add_expense(
    group_id: int,
    request: AddExpenseRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    try:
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
            logger.error(
                f"[AddExpense] Failed to add expense: group_id={group_id}, amount={request.amount}"
            )
            raise HTTPException(status_code=400, detail="Failed to add expense")
        logger.info(
            f"[AddExpense] Expense created: group_id={group_id}, expense_id={result.id}, amount={request.amount}, paid_by={request.paid_by}"
        )

        background_tasks.add_task(
            send_notifications_background,
            group_id,
            request.description,
            request.paid_by,
        )

        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[AddExpense] Exception: group_id={group_id}, error={str(e)}")
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/{expense_id}/split")
def split_expense(
    expense_id: int, request: SplitRequest, db: Session = Depends(get_db)
):
    try:
        results = expense_split_service.split_expense(
            db, expense_id, request.extra_params
        )
        logger.info(
            f"[SplitExpense] Expense split completed: expense_id={expense_id}, splits_count={len(results)}"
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
        if isinstance(e, IntegrityError):
            msg = str(getattr(e, "orig", e))
            if "expense_splits.uq_expense_user" in msg or "Duplicate entry" in msg:
                from app.repositories import expense_repo

                splits = expense_repo.get_expense_splits(db, expense_id)
                return [
                    {
                        "expense_id": s.expense_id,
                        "user_id": s.user_id,
                        "amount_owed": s.amount_owed,
                    }
                    for s in splits
                ]

        logger.error(
            f"[SplitExpense] Split failed: expense_id={expense_id}, error={str(e)}"
        )
        try:
            db.rollback()
            from app.repositories import expense_repo

            expense_repo.delete_expense(db, expense_id)
            logger.info(f"[SplitExpense] Expense rolled back: expense_id={expense_id}")
        except Exception as delete_err:
            logger.error(
                f"[SplitExpense] Failed to rollback expense: expense_id={expense_id}, error={str(delete_err)}"
            )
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
                "amount_owed": s.amount_owed,
            }
            for s in splits
        ]
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
