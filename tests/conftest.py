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
