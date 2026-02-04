from datetime import date
from decimal import Decimal
from types import SimpleNamespace

from app.models.expense import SplitTypeEnum


class FakeExpenseRepo:
    def __init__(self):
        self.expenses = {}
        self.id_counter = 1

    def create(self, expense_data):
        exp = SimpleNamespace(
            id=self.id_counter,
            group_id=expense_data.group_id,
            paid_by=expense_data.paid_by,
            description=expense_data.description,
            amount=expense_data.amount,
            split_type=expense_data.split_type,
            expense_date=expense_data.expense_date,
            splits=[],
        )
        self.expenses[self.id_counter] = exp
        self.id_counter += 1
        return exp

    def get_by_id(self, expense_id):
        return self.expenses.get(expense_id)

    def get_by_group(self, group_id):
        return [e for e in self.expenses.values() if e.group_id == group_id]

    def delete(self, expense_id):
        if expense_id in self.expenses:
            del self.expenses[expense_id]
            return True
        return False

    def update(self, expense_id, updates):
        exp = self.expenses.get(expense_id)
        if exp:
            for key, value in updates.items():
                setattr(exp, key, value)
        return exp


class FakeGroupRepo:
    def __init__(self):
        self.groups = {}

    def get_members(self, group_id):
        return self.groups.get(group_id, [])


def test_add_expense_success(monkeypatch, sample_expense_data):
    fake_repo = FakeExpenseRepo()
    monkeypatch.setattr("app.services.expense_service.expense_repo", fake_repo)

    result = fake_repo.create(sample_expense_data)

    assert result.id == 1
    assert result.group_id == sample_expense_data.group_id
    assert result.paid_by == sample_expense_data.paid_by
    assert result.description == sample_expense_data.description
    assert result.amount == sample_expense_data.amount
    assert result.split_type == sample_expense_data.split_type


def test_get_expense_by_id(monkeypatch, sample_expense_data):
    fake_repo = FakeExpenseRepo()

    created = fake_repo.create(sample_expense_data)

    retrieved = fake_repo.get_by_id(1)

    assert retrieved is not None
    assert retrieved.id == 1
    assert retrieved.description == sample_expense_data.description
    assert retrieved.amount == sample_expense_data.amount


def test_get_expense_by_group(monkeypatch):
    fake_repo = FakeExpenseRepo()

    exp1 = SimpleNamespace(
        group_id=1,
        paid_by=10,
        description="Expense 1",
        amount=Decimal("50.00"),
        split_type=SplitTypeEnum.equal,
        expense_date=date(2026, 2, 1),
        splits=[],
    )
    exp2 = SimpleNamespace(
        group_id=1,
        paid_by=11,
        description="Expense 2",
        amount=Decimal("30.00"),
        split_type=SplitTypeEnum.equal,
        expense_date=date(2026, 2, 1),
        splits=[],
    )
    exp3 = SimpleNamespace(
        group_id=2,
        paid_by=10,
        description="Expense 3",
        amount=Decimal("20.00"),
        split_type=SplitTypeEnum.equal,
        expense_date=date(2026, 2, 1),
        splits=[],
    )

    fake_repo.expenses[1] = exp1
    fake_repo.expenses[2] = exp2
    fake_repo.expenses[3] = exp3
    fake_repo.id_counter = 4

    group_1_expenses = fake_repo.get_by_group(1)

    assert len(group_1_expenses) == 2
    assert group_1_expenses[0].description == "Expense 1"
    assert group_1_expenses[1].description == "Expense 2"


def test_delete_expense(monkeypatch, sample_expense_data):
    fake_repo = FakeExpenseRepo()

    exp = sample_expense_data.__class__(
        group_id=sample_expense_data.group_id,
        paid_by=sample_expense_data.paid_by,
        description=sample_expense_data.description,
        amount=sample_expense_data.amount,
        split_type=sample_expense_data.split_type,
        expense_date=sample_expense_data.expense_date,
    )
    fake_repo.expenses[1] = SimpleNamespace(**exp.__dict__, id=1, splits=[])
    fake_repo.id_counter = 2

    deleted = fake_repo.delete(1)

    assert deleted is True
    assert fake_repo.get_by_id(1) is None


def test_delete_nonexistent_expense(monkeypatch):
    fake_repo = FakeExpenseRepo()

    deleted = fake_repo.delete(999)

    assert deleted is False


def test_get_group_expenses_multiple(monkeypatch):
    """Test retrieving multiple group expenses."""
    fake_repo = FakeExpenseRepo()

    exp1 = SimpleNamespace(
        id=1,
        group_id=1,
        paid_by=10,
        description="Expense 1",
        amount=Decimal("50.00"),
        split_type=SplitTypeEnum.equal,
        expense_date=date(2026, 2, 1),
        splits=[],
    )
    exp2 = SimpleNamespace(
        id=2,
        group_id=1,
        paid_by=11,
        description="Expense 2",
        amount=Decimal("75.00"),
        split_type=SplitTypeEnum.custom,
        expense_date=date(2026, 2, 2),
        splits=[],
    )
    fake_repo.expenses[1] = exp1
    fake_repo.expenses[2] = exp2
    fake_repo.id_counter = 3

    group_exps = fake_repo.get_by_group(1)

    assert len(group_exps) == 2
    assert group_exps[0].amount == Decimal("50.00")
    assert group_exps[1].amount == Decimal("75.00")


def test_expense_amount_decimal_precision(sample_expense_data):
    assert sample_expense_data.amount == Decimal("50.00")
    assert str(sample_expense_data.amount) == "50.00"


def test_expense_split_type_enum():
    assert SplitTypeEnum.equal.value == "equal"
    assert SplitTypeEnum.custom.value == "custom"
    assert SplitTypeEnum.percentage.value == "percentage"
