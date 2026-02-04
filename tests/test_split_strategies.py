from decimal import Decimal
from app.services.split_type import (
    SplitFactory,
    EqualSplit,
    CustomSplit,
    PercentageSplit,
)
from app.models.expense import SplitTypeEnum


def test_equal_split(sample_members):
    strategy = EqualSplit()
    members = [m.id for m in sample_members]
    res = strategy.calculate(90.0, members)
    assert len(res) == len(sample_members)
    assert all(res[u] == 30.0 for u in members)


def test_custom_split_with_remaining(sample_members):
    strategy = CustomSplit()
    members = [m.id for m in sample_members]
    extra = {"splits": {members[1]: 10.0}, "paid_by": members[0]}
    res = strategy.calculate(100.0, members, extra)
    assert res[members[0]] == 90.0
    assert res[members[1]] == 10.0


def test_percentage_split_rounding_and_remaining(sample_members):
    strategy = PercentageSplit()
    members = [m.id for m in sample_members]
    extra = {
        "percentages": {
            str(members[0]): 50,
            str(members[1]): 30,
            str(members[2]): 20,
        },
        "paid_by": members[0],
    }
    res = strategy.calculate(100.0, members, extra)
    assert res[members[0]] == 50.0
    assert res[members[1]] == 30.0
    assert res[members[2]] == 20.0


def test_factory_returns_correct_type():
    assert isinstance(SplitFactory.get_split_type(SplitTypeEnum.equal), EqualSplit)
    assert isinstance(SplitFactory.get_split_type(SplitTypeEnum.custom), CustomSplit)
    assert isinstance(
        SplitFactory.get_split_type(SplitTypeEnum.percentage), PercentageSplit
    )
