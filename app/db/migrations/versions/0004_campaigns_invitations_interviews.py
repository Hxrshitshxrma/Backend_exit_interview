"""add campaigns, campaign_employees, employee_invitations, email_logs, interview_sessions

Revision ID: 0004
Revises: 0003
Create Date: 2026-09-08

"""
from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0004"
down_revision: Union[str, None] = "0003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

campaign_status_enum = postgresql.ENUM(
    "DRAFT", "SCHEDULED", "ACTIVE", "COMPLETED", "EXPIRED", "CANCELLED", name="campaign_status"
)
invitation_status_enum = postgresql.ENUM("NOT_SENT", "SENT", "FAILED", name="invitation_status")
campaign_interview_status_enum = postgresql.ENUM(
    "NOT_STARTED", "IN_PROGRESS", "COMPLETED", "EXPIRED", "CANCELLED", name="campaign_interview_status"
)
invitation_token_status_enum = postgresql.ENUM(
    "PENDING", "ACCEPTED", "EXPIRED", "REVOKED", name="invitation_token_status"
)
email_type_enum = postgresql.ENUM(
    "INVITATION", "REMINDER", "COMPLETION_CONFIRMATION", "HR_NOTIFICATION", name="email_type"
)
email_status_enum = postgresql.ENUM("SENT", "FAILED", name="email_status")
interview_session_status_enum = postgresql.ENUM(
    "NOT_STARTED", "IN_PROGRESS", "COMPLETED", "EXPIRED", "CANCELLED", "ERROR", name="interview_session_status"
)


def upgrade() -> None:
    bind = op.get_bind()
    for enum_type in (
        campaign_status_enum,
        invitation_status_enum,
        campaign_interview_status_enum,
        invitation_token_status_enum,
        email_type_enum,
        email_status_enum,
        interview_session_status_enum,
    ):
        enum_type.create(bind, checkfirst=True)

    op.create_table(
        "campaigns",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("company_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("companies.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("instructions", sa.Text(), nullable=True),
        sa.Column("start_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("end_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", campaign_status_enum, nullable=False, server_default="DRAFT"),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_campaigns_company_id", "campaigns", ["company_id"])

    op.create_table(
        "campaign_employees",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("campaign_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("campaigns.id", ondelete="CASCADE"), nullable=False),
        sa.Column("employee_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("employees.id", ondelete="CASCADE"), nullable=False),
        sa.Column("invitation_status", invitation_status_enum, nullable=False, server_default="NOT_SENT"),
        sa.Column("interview_status", campaign_interview_status_enum, nullable=False, server_default="NOT_STARTED"),
        sa.Column("invited_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_reminded_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("campaign_id", "employee_id", name="uq_campaign_employee"),
    )
    op.create_index("ix_campaign_employees_campaign_id", "campaign_employees", ["campaign_id"])
    op.create_index("ix_campaign_employees_employee_id", "campaign_employees", ["employee_id"])
