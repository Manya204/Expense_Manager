from sqlalchemy.orm import Session
from app.models.settlement import Settlement
from typing import List


def create_settlement(
    db: Session, group_id: int, from_user_id: int, to_user_id: int, amount: float
):
    settlement = Settlement(
        group_id=group_id,
        from_user_id=from_user_id,
        to_user_id=to_user_id,
        amount=amount,
    )
    db.add(settlement)
    db.commit()
    db.refresh(settlement)
    return settlement


def get_settled_amounts(db: Session, group_id: int) -> dict:
    """
    Returns a dict mapping (from_user_id, to_user_id) -> total_amount settled
    """
    settlements = db.query(Settlement).filter(Settlement.group_id == group_id).all()
    settled = {}
    for s in settlements:
        key = (s.from_user_id, s.to_user_id)
        settled[key] = settled.get(key, 0) + float(s.amount)
    return settled


def get_group_settlements(db: Session, group_id: int) -> List[Settlement]:
    """Get all settlements for a group"""
    return db.query(Settlement).filter(Settlement.group_id == group_id).all()
