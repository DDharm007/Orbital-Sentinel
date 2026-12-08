from backend.app.api.v1.router import health, readiness


def test_health_contract():
    result = health()
    assert result.status == "ok"
    assert result.service == "Orbital Sentinel"


def test_readiness_does_not_claim_dataset_is_loaded():
    result = readiness()
    assert result.status == "ready"
    assert result.checks["dataset"] == "not_configured"
