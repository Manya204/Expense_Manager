import pytest
from types import SimpleNamespace
from fastapi import HTTPException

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
        return [SimpleNamespace(id=m, user_name=f"User{m}") for m in self._members]


def test_split_expense_creates_splits(monkeypatch):
    expense = SimpleNamespace(
        id=10, group_id=7, paid_by=1, amount=100.0, split_type="equal"
    )
    fake_exp_repo = FakeExpenseRepo(expense)
    fake_split_repo = FakeSplitRepo()
    fake_group_repo = FakeGroupRepo([1, 2, 3])

    monkeypatch.setattr(
        "app.services.expense_split_service.expense_repo", fake_exp_repo
    )
    monkeypatch.setattr(
        "app.services.expense_split_service.group_repo", fake_group_repo
    )
    monkeypatch.setattr(
        "app.services.expense_split_service.expense_split_repo", fake_split_repo
    )

    results = expense_split_service.split_expense(None, 10)
    assert len(results) == 3
    assert all(hasattr(r, "user_id") for r in results)


def test_split_expense_when_already_split_raises(monkeypatch):
    expense = SimpleNamespace(
        id=11, group_id=7, paid_by=1, amount=50.0, split_type="equal"
    )
    fake_exp_repo = FakeExpenseRepo(expense)

    def fake_get_splits(db, expense_id):
        return [SimpleNamespace(expense_id=expense_id, user_id=2, amount_owed=25.0)]

    monkeypatch.setattr(
        "app.services.expense_split_service.expense_repo", fake_exp_repo
    )
    monkeypatch.setattr(
        "app.services.expense_split_service.expense_repo.get_expense_splits",
        fake_get_splits,
    )

    with pytest.raises(HTTPException):
        expense_split_service.split_expense(None, 11)
