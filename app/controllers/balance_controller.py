from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.dependencies import get_db
from app.services import balance_service
from app.interfaces.balance_interface import UserBalanceResponse

router = APIRouter()


@router.get("/{groupId}/{userId}", response_model=UserBalanceResponse)
def get_user_balances(groupId: int, userId: int, db: Session = Depends(get_db)):
    """Get balance for user in group with settlement details.

    Usage: /balances/3/5
    """
    return balance_service.get_user_balances(db, groupId, userId)
