from app.services.balance_service import generate_settlement_pairs


def test_generate_settlement_simple():
    balances = {1: 50.0, 2: -30.0, 3: -20.0}
    settlements = generate_settlement_pairs(balances)
    assert len(settlements) == 2
    assert settlements[0]["from_user_id"] in (2, 3)
    assert settlements[0]["to_user_id"] == 1
    amounts = sorted([s["amount"] for s in settlements])
    assert amounts == [20.0, 30.0]


def test_generate_settlement_equal_creditors_debtors():
    balances = {1: 100.0, 2: -50.0, 3: -50.0}
    settlements = generate_settlement_pairs(balances)
    assert len(settlements) == 2
    total = sum(s["amount"] for s in settlements)
    assert total == 100.0
