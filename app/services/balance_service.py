from typing import Dict, List
from fastapi import HTTPException
from sqlalchemy.orm import Session
import logging
from app.repositories import balance_repo, settlement_repo
from app.interfaces.balance_interface import UserBalanceResponse, BalanceDetail

logger = logging.getLogger(__name__)


def calculate_group_balances(db: Session, group_id: int) -> Dict[int, float]:
    try:
        splits = balance_repo.get_group_expense_splits(db, group_id)
        balances: Dict[int, float] = {}

        for s in splits:
            balances[s.user_id] = balances.get(s.user_id, 0) - float(s.amount_owed)
            balances[s.expense.paid_by] = balances.get(s.expense.paid_by, 0) + float(
                s.amount_owed
            )

        settled = settlement_repo.get_settled_amounts(db, group_id)
        for (from_uid, to_uid), amount in settled.items():
            balances[from_uid] = balances.get(from_uid, 0) + float(amount)
            balances[to_uid] = balances.get(to_uid, 0) - float(amount)

        logger.info(
            f"[CalculateBalances] Group balances computed: group_id={group_id}, users_count={len(balances)}"
        )
        return balances
    except Exception as e:
        logger.error(
            f"[CalculateBalances] Error calculating balances: group_id={group_id}, error={str(e)}"
        )
        raise


def generate_settlement_pairs(balances: Dict[int, float]) -> List[Dict]:
    try:
        creditors = [(uid, bal) for uid, bal in balances.items() if bal > 0]
        debtors = [(uid, bal) for uid, bal in balances.items() if bal < 0]

        settlements = []
        i, j = 0, 0
        while i < len(debtors) and j < len(creditors):
            debtor_id, debtor_bal = debtors[i]
            creditor_id, creditor_bal = creditors[j]

            payment = min(abs(debtor_bal), creditor_bal)
            settlements.append(
                {
                    "from_user_id": debtor_id,
                    "to_user_id": creditor_id,
                    "amount": payment,
                }
            )

            debtors[i] = (debtor_id, debtor_bal + payment)
            creditors[j] = (creditor_id, creditor_bal - payment)

            if debtors[i][1] == 0:
                i += 1
            if creditors[j][1] == 0:
                j += 1

        logger.info(
            f"[GenerateSettlements] Settlement pairs generated: pairs_count={len(settlements)}"
        )
        return settlements
    except Exception as e:
        logger.error(
            f"[GenerateSettlements] Error generating settlement pairs: error={str(e)}"
        )
        raise


def get_user_balances(db: Session, group_id: int, user_id: int) -> UserBalanceResponse:
    balances = calculate_group_balances(db, group_id)
    if user_id not in balances:
        raise HTTPException(status_code=404, detail="User not in group")

    settlements = generate_settlement_pairs(balances)

    details: List[BalanceDetail] = []
    for s in settlements:
        if s["from_user_id"] == user_id:
            details.append(BalanceDetail(user_id=s["to_user_id"], amount=-s["amount"]))
        elif s["to_user_id"] == user_id:
            details.append(BalanceDetail(user_id=s["from_user_id"], amount=s["amount"]))

    return UserBalanceResponse(
        user_id=user_id,
        group_id=group_id,
        net_balance=balances[user_id],
        details=details,
    )
