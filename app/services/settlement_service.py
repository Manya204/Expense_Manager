from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.repositories import settlement_repo
from app.interfaces.settlement_interface import SettlementCreate, SettlementResponse


def record_settlement(
    db: Session, settlement_create: SettlementCreate
) -> SettlementResponse:
    """
    Record a settlement between two users in a group.

    This reduces the pending balance between the two users.
    """
    if settlement_create.from_user_id == settlement_create.to_user_id:
        raise HTTPException(status_code=400, detail="Cannot settle with yourself")

    if settlement_create.amount <= 0:
        raise HTTPException(
            status_code=400, detail="Settlement amount must be positive"
        )

    # Create and return the settlement
    settlement = settlement_repo.create_settlement(
        db,
        settlement_create.group_id,
        settlement_create.from_user_id,
        settlement_create.to_user_id,
        settlement_create.amount,
    )

    return SettlementResponse.from_attributes(settlement)
