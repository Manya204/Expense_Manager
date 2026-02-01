from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import logging
from app.db.session import SessionLocal
from app.services import settlement_service
from app.interfaces.settlement_interface import SettlementCreate, SettlementResponse

logger = logging.getLogger(__name__)
router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/", response_model=SettlementResponse)
def create_settlement(settlement: SettlementCreate, db: Session = Depends(get_db)):
    try:
        result = settlement_service.record_settlement(db, settlement)
        logger.info(
            f"[Settlement] Settlement recorded: from_user={settlement.from_user_id}, to_user={settlement.to_user_id}, amount={settlement.amount}, group_id={settlement.group_id}"
        )
        return result
    except Exception as e:
        logger.error(
            f"[Settlement] Settlement recording failed: from_user={settlement.from_user_id}, to_user={settlement.to_user_id}, error={str(e)}"
        )
        raise
