"""
Campaign business logic.

Status computation (`refresh_status`) is the key piece: `ACTIVE`/`EXPIRED`
are never set directly by an API call — they're derived from server time
compared against `start_at`/`end_at`, exactly as section 25 of the spec
requires ("Never rely on frontend clock"). The only status a caller can set
directly is `CANCELLED` (and `DRAFT`, only at creation with no employees
assigned yet).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import CampaignInvalidScheduleError, ConflictError, NotFoundError, ValidationAppError
from app.models.campaign import Campaign, CampaignStatus
from app.models.campaign_employee import CampaignEmployee, CampaignInterviewStatus
from app.models.employee import Employee
from app.repositories import campaign_repository as repo
from app.schemas.campaign import CampaignCreateRequest, CampaignUpdateRequest
from app.services import audit_service
from app.services.audit_service import AuditAction


def _validate_schedule(start_at: datetime, end_at: datetime) -> None:
    if start_at >= end_at:
        raise CampaignInvalidScheduleError("start_at must be strictly before end_at.")


def _validate_employee_ids(db: Session, company_id: uuid.UUID, employee_ids: list[uuid.UUID]) -> list[Employee]:
    if not employee_ids:
        return []
    stmt = select(Employee).where(Employee.company_id == company_id, Employee.id.in_(employee_ids))
    found = list(db.execute(stmt).scalars().all())
    found_ids = {e.id for e in found}
    missing = [str(eid) for eid in employee_ids if eid not in found_ids]
    if missing:
        # Deliberately a generic validation error, not 404: this is a
        # request-shape problem ("some of the IDs you sent don't belong to
        # your company"), not "the campaign resource wasn't found".
        raise ValidationAppError(
            "One or more employee_ids are invalid or do not belong to your company: " + ", ".join(missing)
        )
    return found
