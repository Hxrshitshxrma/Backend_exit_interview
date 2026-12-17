"""add reports table

Revision ID: 0006
Revises: 0005
Create Date: 2026-09-09

"""
from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0006"
down_revision: Union[str, None] = "0005"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

report_format_enum = postgresql.ENUM("PDF", "EXCEL", name="report_format")
report_status_enum = postgresql.ENUM("COMPLETED", "FAILED", name="report_status")


def upgrade() -> None:
    bind = op.get_bind()
    report_format_enum.create(bind, checkfirst=True)
    report_status_enum.create(bind, checkfirst=True)
