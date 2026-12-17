"""
Invitation / reminder orchestration, and employee-access token redemption.

Two audiences use this module:
  - HR, via POST /hr/campaigns/{id}/invitations and /reminders
  - The employee's browser, via POST /auth/employee-access (token redemption)
"""
from __future__ import annotations

import hashlib
import secrets
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import CampaignExpiredError, ConflictError, NotFoundError, ValidationAppError
from app.models.campaign import CampaignStatus
from app.models.campaign_employee import CampaignEmployee, CampaignInterviewStatus, InvitationStatus
from app.models.email_log import EmailLog, EmailStatus, EmailType
from app.models.employee import Employee, EmployeeStatus
from app.models.employee_invitation import EmployeeInvitation, InvitationTokenStatus
from app.models.user import User, UserRole
from app.repositories import campaign_repository as campaign_repo
from app.repositories import employee_invitation_repository as invitation_repo
from app.schemas.invitation import BulkEmailResponse, BulkEmailResultItem
from app.services import campaign_service, email_service
from app.services import audit_service
from app.services.audit_service import AuditAction


def _hash_token(raw_token: str) -> str:
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def _build_access_url(raw_token: str) -> str:
    return f"{settings.FRONTEND_URL}{settings.EMPLOYEE_ACCESS_URL_PATH}?token={raw_token}"


def _issue_invitation_token(db: Session, company_id: uuid.UUID, employee_id: uuid.UUID, campaign_id: uuid.UUID) -> str:
    # Only one valid (PENDING) token per employee+campaign at a time.
    invitation_repo.revoke_pending_for_employee_campaign(db, employee_id, campaign_id)

    raw_token = secrets.token_urlsafe(32)
    invitation = EmployeeInvitation(
        id=uuid.uuid4(),
        company_id=company_id,
        employee_id=employee_id,
        campaign_id=campaign_id,
        token_hash=_hash_token(raw_token),
        status=InvitationTokenStatus.PENDING,
        expires_at=datetime.now(timezone.utc) + timedelta(days=settings.INVITATION_TOKEN_EXPIRY_DAYS),
    )
    db.add(invitation)
    db.flush()
    return raw_token


def _log_email(
    db: Session,
    company_id: uuid.UUID,
    *,
    campaign_id: uuid.UUID | None,
    employee_id: uuid.UUID | None,
    email_type: EmailType,
    recipient_email: str,
    subject: str,
    result,
) -> None:
    db.add(
        EmailLog(
            id=uuid.uuid4(),
            company_id=company_id,
            campaign_id=campaign_id,
            employee_id=employee_id,
            email_type=email_type,
            recipient_email=recipient_email,
            subject=subject,
            status=EmailStatus.SENT if result.success else EmailStatus.FAILED,
            provider_response=result.provider_response,
        )
    )

