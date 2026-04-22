from returnos.services.risk_service import _decide


def test_risk_threshold_decision_rules():
    assert _decide(0.2) == "approve"
    assert _decide(0.5) == "review"
    assert _decide(0.8) == "deny"
