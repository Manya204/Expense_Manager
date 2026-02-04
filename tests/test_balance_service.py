from types import SimpleNamespace
from app.services.balance_service import calculate_group_balances


class FakeSplit:
    def __init__(self, expense_paid_by, user_id, amount_owed):
        self.user_id = user_id
        self.amount_owed = amount_owed
        self.expense = SimpleNamespace(paid_by=expense_paid_by)


def test_calculate_group_balances_with_settlements(monkeypatch, sample_balances):
    splits = [FakeSplit(1, 2, sample_balances[2]), FakeSplit(1, 3, sample_balances[3])]

    def fake_get_splits(db, group_id):
        return splits

    def fake_get_settled(db, group_id):
        return {(2, 1): 10.0}

    monkeypatch.setattr(
        "app.repositories.balance_repo.get_group_expense_splits", fake_get_splits
    )
    monkeypatch.setattr(
        "app.repositories.settlement_repo.get_settled_amounts", fake_get_settled
    )

    balances = calculate_group_balances(None, 7)
