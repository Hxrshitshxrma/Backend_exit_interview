"""
Employee interview session management.

`start_interview` is the security-critical function in this whole backend:
it is the ONLY path that may put an employee in front of the AI interview,
and it re-derives every fact it needs (campaign membership, campaign
window, completion state, disabled state) from the database using the
authenticated employee's own identity — never from anything the client
claims. This directly implements the spec's 10-step "Interview start
logic" checklist; each check below is numbered to match it.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.exceptions import (
    ForbiddenError,
    InterviewAlreadyCompletedError,
    InterviewNotAvailableError,
    NotFoundError,
)
from app.models.campaign import CampaignStatus
from app.models.campaign_employee import CampaignInterviewStatus
from app.models.employee import Employee, EmployeeStatus
from app.models.interview_session import InterviewSession, InterviewSessionStatus
from app.repositories import campaign_repository as campaign_repo
from app.repositories import interview_repository as interview_repo
from app.services import ai_interview_service
from app.services import audit_service
from app.services.audit_service import AuditAction
from app.services.campaign_service import compute_status as compute_campaign_status


def _get_employee_or_404(db: Session, company_id: uuid.UUID, employee_id: uuid.UUID) -> Employee:
    employee = db.get(Employee, employee_id)
    if employee is None or employee.company_id != company_id:
        raise NotFoundError("Employee record not found.")
    return employee


def get_employee_interview_view(db: Session, company_id: uuid.UUID, employee_id: uuid.UUID):
    """Backing logic for GET /api/v1/employee/interview — never raises for 'nothing assigned yet'."""
    result = campaign_repo.get_active_assignment_for_employee(db, company_id, employee_id)
    if result is None:
        return {"available": False, "status": None, "reason": "No interview has been assigned to you yet.", "campaign": None, "session": None}
