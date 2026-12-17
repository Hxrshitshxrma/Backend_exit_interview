from datetime import datetime, timedelta, timezone

from tests.conftest import auth_header, create_employee, register_hr


def test_security_headers_present_on_every_response(client):
    response = client.get("/health")
    assert response.headers.get("x-content-type-options") == "nosniff"
    assert response.headers.get("x-frame-options") == "DENY"
    assert response.headers.get("referrer-policy") == "strict-origin-when-cross-origin"


def test_api_responses_are_never_cached(client, mock_clerk_user):
    headers = register_hr(client, mock_clerk_user, "clerk_sec_1", "Cache Test Co", "hr@cachetest.com")
    response = client.get("/api/v1/me", headers=headers)
    assert response.headers.get("cache-control") == "no-store"


def test_rate_limit_triggers_on_register_company(client, monkeypatch):
    from app.core.config import settings
    from app.core.middleware import reset_rate_limits

    monkeypatch.setattr(settings, "RATE_LIMIT_ENABLED", True)
    reset_rate_limits()

    statuses = []
    for _ in range(15):
        r = client.post(
            "/api/v1/auth/register-company",
            json={"company_name": "Rate Test", "name": "y", "email": "y@ratetest.com"},
            headers=auth_header("some-token"),
        )
        statuses.append(r.status_code)
    assert 429 in statuses


def test_production_config_validation_rejects_placeholders():
    from app.core.config import Settings, validate_production_config

    prod = Settings(APP_ENV="production")
    try:
        validate_production_config(prod)
        assert False, "should have raised"
    except RuntimeError as e:
        assert "SECRET_KEY" in str(e)
        assert "CLERK_JWKS_URL" in str(e)
