from app.services.split_type import (
    SplitFactory,
    EqualSplit,
    CustomSplit,
    PercentageSplit,
)
from app.models.expense import SplitTypeEnum


def test_equal_split():
    strategy = EqualSplit()
    members = [1, 2, 3]
    res = strategy.calculate(90.0, members)
    assert len(res) == 3
    assert all(res[u] == 30.0 for u in members)


def test_custom_split_with_remaining():
    strategy = CustomSplit()
    members = [1, 2, 3]
    extra = {"splits": {2: 10.0}, "paid_by": 1}
    res = strategy.calculate(100.0, members, extra)
    assert res[1] == 90.0
    assert res[2] == 10.0


def test_percentage_split_rounding_and_remaining():
    strategy = PercentageSplit()
    members = [1, 2, 3]
    extra = {"percentages": {"1": 50, "2": 30, "3": 20}, "paid_by": 1}
    res = strategy.calculate(100.0, members, extra)
    assert res[1] == 50.0
    assert res[2] == 30.0
    assert res[3] == 20.0


def test_factory_returns_correct_type():
    assert isinstance(SplitFactory.get_split_type(SplitTypeEnum.equal), EqualSplit)
    assert isinstance(SplitFactory.get_split_type(SplitTypeEnum.custom), CustomSplit)
    assert isinstance(
        SplitFactory.get_split_type(SplitTypeEnum.percentage), PercentageSplit
    )
