"""
Employee business logic.

Every function here takes a `company_id` (resolved server-side from the
authenticated user — never trust one from the request body) and delegates
data access to `app.repositories.employee_repository`, which enforces the
company_id filter at the query level.
"""
from __future__ import annotations

import uuid

from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.models.employee import Employee, EmployeeStatus
from app.repositories import employee_repository as repo
from app.schemas.employee import EmployeeCreateRequest, EmployeeUpdateRequest
from app.services import audit_service
from app.services.audit_service import AuditAction


def create_employee(
    db: Session, company_id: uuid.UUID, payload: EmployeeCreateRequest, actor_user_id: uuid.UUID | None = None
) -> Employee:
    if repo.get_by_employee_code(db, company_id, payload.employee_id) is not None:
        raise ConflictError(f"An employee with employee ID '{payload.employee_id}' already exists.")
    if repo.get_by_email(db, company_id, payload.email) is not None:
        raise ConflictError(f"An employee with email '{payload.email}' already exists.")

    employee = Employee(
        id=uuid.uuid4(),
        company_id=company_id,
        name=payload.name,
        email=payload.email,
        employee_id=payload.employee_id,
        department=payload.department,
        designation=payload.designation,
        last_working_date=payload.last_working_date,
        status=payload.status,
    )
    db.add(employee)
    db.flush()
