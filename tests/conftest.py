"""
Shared test fixtures.

Tests run against a real Postgres instance (Neon-compatible SQL, including
UUID/enum types actually used in production) rather than SQLite, since the
schema relies on Postgres-specific types. Point TEST_DATABASE_URL at a
throwaway database — e.g. the `db` service in docker-compose.yml:

    TEST_DATABASE_URL=postgresql+psycopg://user:password@localhost:5432/exit_interview_test

Clerk token verification is monkeypatched in these tests: we're testing our
own authorization/tenant logic, not Clerk's signature verification, which
has no business logic of ours to break.
"""
from __future__ import annotations

import os
import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.db.database import Base, get_db
from app.main import app

TEST_DATABASE_URL = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+psycopg://user:password@localhost:5432/exit_interview_test",
)


@pytest.fixture(scope="session")
def engine():
    eng = create_engine(TEST_DATABASE_URL)
    # Import all models so metadata is complete before create_all.
    from app.models import (
        audit_log,
        campaign,
        campaign_employee,
        company,
        email_log,
        employee,
        employee_import,
        employee_invitation,
        interview_result,
        interview_session,
        report,
        user,
    )  # noqa: F401

    Base.metadata.create_all(eng)
    yield eng
    Base.metadata.drop_all(eng)


@pytest.fixture()
def db_session(engine):
    connection = engine.connect()
    transaction = connection.begin()
    SessionLocal = sessionmaker(bind=connection, autoflush=False, autocommit=False)
    session = SessionLocal()

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(autouse=True)
def _disable_rate_limiting_by_default(monkeypatch):
    """
    The rate limiter's counters are process-lifetime, not per-request, and
    every test's TestClient reports the same fake client IP — so without
    this, unrelated tests across the whole suite would share one bucket
    and start tripping 429s on each other after ~10 total calls to
    register-company. Disabled globally here; the one test that actually
    exercises the limiter (test_rate_limit_triggers_on_register_company)
    re-enables it and resets counters for just that test.
    """
    from app.core.config import settings
    from app.core.middleware import reset_rate_limits

    monkeypatch.setattr(settings, "RATE_LIMIT_ENABLED", False)
    reset_rate_limits()
    yield
    reset_rate_limits()
