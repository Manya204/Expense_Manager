import pytest
from types import SimpleNamespace
from datetime import date
from decimal import Decimal

from app.models.expense import SplitTypeEnum


@pytest.fixture
def sample_expense_data():
    return SimpleNamespace(
        group_id=1,
        paid_by=10,
        description="Lunch",
        amount=Decimal("50.00"),
        split_type=SplitTypeEnum.equal,
        expense_date=date(2026, 2, 1)
    )


@pytest.fixture
def sample_members():
    return [
        SimpleNamespace(id=1, user_name="User1"),
        SimpleNamespace(id=2, user_name="User2"),
        SimpleNamespace(id=3, user_name="User3"),
    ]


@pytest.fixture
def sample_balances():
    return {
        1: 50.0,      
        2: -30.0,     
        3: -20.0,     
    }

