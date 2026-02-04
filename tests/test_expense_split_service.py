import pytest
from types import SimpleNamespace
from fastapi import HTTPException
from decimal import Decimal

from app.services import expense_split_service


class FakeSplitRepo:
    def __init__(self):
        self.added = []

    def add_expense_split(self, db, expense_id, user_id, amount_owed):
        obj = SimpleNamespace(
            expense_id=expense_id, user_id=user_id, amount_owed=amount_owed
        )
        self.added.append(obj)
        return obj


class FakeExpenseRepo:
    def __init__(self, expense):
        self._expense = expense

    def get_expense_by_id(self, db, expense_id):
        return self._expense

    def get_expense_splits(self, db, expense_id):
        return []


class FakeGroupRepo:
    def __init__(self, members):
        self._members = members

    def get_group_members(self, db, group_id):
        return self._members


def test_split_expense_creates_splits(monkeypatch, sample_expense_data, sample_members):
    expense = SimpleNamespace(
        id=sample_expense_data.group_id,
        group_id=sample_expense_data.group_id,
        paid_by=sample_expense_data.paid_by,
        amount=sample_expense_data.amount,
        split_type=sample_expense_data.split_type,
    )
    fake_exp_repo = FakeExpenseRepo(expense)
    fake_split_repo = FakeSplitRepo()
    fake_group_repo = FakeGroupRepo(sample_members)

    monkeypatch.setattr(
        "app.services.expense_split_service.expense_repo", fake_exp_repo
    )
    monkeypatch.setattr(
        "app.services.expense_split_service.group_repo", fake_group_repo
    )
    monkeypatch.setattr(
        "app.services.expense_split_service.expense_split_repo", fake_split_repo
    )

    results = expense_split_service.split_expense(None, sample_expense_data.group_id)
    assert len(results) == len(sample_members)
    assert all(hasattr(r, "user_id") for r in results)


def test_split_expense_when_already_split_raises(monkeypatch, sample_expense_data):
    expense = SimpleNamespace(
        id=11,
        group_id=sample_expense_data.group_id,
        paid_by=sample_expense_data.paid_by,
        amount=sample_expense_data.amount,
        split_type=sample_expense_data.split_type,
    )
    fake_exp_repo = FakeExpenseRepo(expense)

    def fake_get_splits(db, expense_id):
        return [SimpleNamespace(expense_id=expense_id, user_id=2, amount_owed=Decimal("25.00"))]

    monkeypatch.setattr(
        "app.services.expense_split_service.expense_repo", fake_exp_repo
    )
    monkeypatch.setattr(
        "app.services.expense_split_service.expense_repo.get_expense_splits",
        fake_get_splits,
    )

    with pytest.raises(HTTPException):
        expense_split_service.split_expense(None, 11)
