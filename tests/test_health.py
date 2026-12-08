from backend.app.api.v1 import router
from backend.app.api.v1.router import health, readiness


def test_health_contract():
    result = health()
    assert result.status == "ok"
    assert result.service == "Orbital Sentinel"


def test_readiness_reflects_database_state(monkeypatch):
    monkeypatch.setattr(router, "database_probe", lambda: True)
    result = readiness()
    assert result.status == "ready"
    assert result.checks["database"] == "ok"
