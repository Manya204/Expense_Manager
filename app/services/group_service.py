from sqlalchemy.orm import Session
from app.repositories import group_repo
from app.services import balance_service
from fastapi import HTTPException
import logging

logger = logging.getLogger(__name__)


def create_group(db: Session, group_name: str, description: str | None = None, user_id: int = None):
    group = group_repo.create_group(db, user_id, group_name, description)
    group_repo.add_member(db, group.id, user_id)
    return group


def add_member(db: Session, group_id: int, user_id: int):
    return group_repo.add_member(db, group_id, user_id)


def get_user_groups(db: Session, user_id: int):
    return group_repo.get_groups_by_user(db, user_id)


def get_group_members(db: Session, group_id: int):
    return group_repo.get_group_members(db, group_id)


def remove_member(db: Session, group_id: int, user_id: int):
    try:
        balances = balance_service.calculate_group_balances(db, group_id)
        user_balance = balances.get(user_id, 0)

        if user_balance != 0:
            logger.warning(
                f"[RemoveMember] Cannot remove user with unsettled balance: group_id={group_id}, user_id={user_id}, balance={user_balance}"
            )
            raise HTTPException(
                status_code=400,
                detail=f"User has an unsettled balance of {user_balance}. Please settle all debts before removing this member.",
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            f"[RemoveMember] Error checking balance: group_id={group_id}, user_id={user_id}, error={str(e)}"
        )
        raise HTTPException(status_code=500, detail="Error verifying member balance")

    success = group_repo.remove_member(db, group_id, user_id)
    if not success:
        raise HTTPException(status_code=404, detail="Member not found in group")

    logger.info(
        f"[RemoveMember] Member removed: group_id={group_id}, user_id={user_id}"
    )
    return {"message": "Member removed", "group_id": group_id, "user_id": user_id}
