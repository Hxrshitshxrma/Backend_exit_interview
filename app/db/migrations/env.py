from __future__ import annotations

import sys
from logging.config import fileConfig
from pathlib import Path

from alembic import context
from sqlalchemy import engine_from_config, pool

# Make the `app` package importable when alembic is run from the project root.
sys.path.append(str(Path(__file__).resolve().parents[3]))

from app.core.config import settings  # noqa: E402
from app.db.database import Base  # noqa: E402

# Import every model module so Base.metadata is fully populated before
# autogenerate runs. As new phases add models, import them here too.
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
    )  # noqa: E402,F401

config = context.config
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)
