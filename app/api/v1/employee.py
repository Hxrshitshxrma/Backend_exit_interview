"""
Employee-facing endpoints.

Every endpoint here depends on `require_employee` AND scopes every query by
the CALLER's own `current_user.employee_id` + `company_id` — an employee
can only ever see or act on their own record. There is deliberately no
"employee_id" path parameter anywhere in this router.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies import require_employee
from app.core.exceptions import NotFoundError
from app.db.database import get_db
from app.models.user import User
from app.schemas.employee_me import EmployeeMeResponse
from app.schemas.interview import (
    CampaignSummary,
    EmployeeInterviewResponse,
    InterviewSessionSummary,
    InterviewStartResponse,
    InterviewStatusResponse,
)
from app.services import interview_service

router = APIRouter(prefix="/employee", tags=["employee"], dependencies=[Depends(require_employee)])


def _require_linked_employee_id(current_user: User) -> None:
    if current_user.employee_id is None:
        raise NotFoundError("No employee record is linked to your account.")


@router.get("/me", response_model=EmployeeMeResponse, summary="Get the authenticated employee's own profile")
def get_employee_me(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_employee),
) -> EmployeeMeResponse:
    from app.models.employee import Employee
