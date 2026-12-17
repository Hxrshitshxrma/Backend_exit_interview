"""
Data-access layer for employees.

Every method here takes `company_id` as a required argument and applies it
as a WHERE filter. This is the enforcement point for tenant isolation:
services must never query the `Employee` model directly, and no method here
accepts an unscoped query. This makes an IDOR bug (accidentally returning
another tenant's row) require someone to actively remove the filter, rather
than simply forget to add one.
"""
from __future__ import annotations

import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.employee import Employee, EmployeeStatus


def get_by_id(db: Session, company_id: uuid.UUID, employee_id: uuid.UUID) -> Employee | None:
    stmt = select(Employee).where(Employee.company_id == company_id, Employee.id == employee_id)
    return db.execute(stmt).scalar_one_or_none()


def get_by_employee_code(db: Session, company_id: uuid.UUID, employee_code: str) -> Employee | None:
    stmt = select(Employee).where(
        Employee.company_id == company_id, Employee.employee_id == employee_code
    )
    return db.execute(stmt).scalar_one_or_none()


def get_by_email(db: Session, company_id: uuid.UUID, email: str) -> Employee | None:
    stmt = select(Employee).where(Employee.company_id == company_id, Employee.email == email)
    return db.execute(stmt).scalar_one_or_none()


def list_paginated(
    db: Session,
    company_id: uuid.UUID,
    *,
    search: str | None,
    department: str | None,
    status: EmployeeStatus | None,
    page: int,
    limit: int,
) -> tuple[list[Employee], int]:
    stmt = select(Employee).where(Employee.company_id == company_id)
    count_stmt = select(func.count()).select_from(Employee).where(Employee.company_id == company_id)
