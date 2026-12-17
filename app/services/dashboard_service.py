"""
HR dashboard metrics.

NOTE (Phase 2 → later phases): `interview_sessions` doesn't exist yet
(that lands in Phase 6). Until then, interview-related counts are derived
from `Employee.status`, which already models interview lifecycle states
(INTERVIEW_PENDING / INTERVIEW_IN_PROGRESS / INTERVIEW_COMPLETED). This
keeps the response contract in API_CONTRACT.md stable for the frontend
from day one — the *values* get more accurate in Phase 6/7 when they're
recomputed from real interview_sessions + campaign windows instead, but
the shape of `GET /api/v1/hr/dashboard` will not change.
"""
from __future__ import annotations

import uuid

from sqlalchemy.orm import Session

from app.models.employee import EmployeeStatus
from app.repositories import employee_repository as repo
from app.schemas.dashboard import HRDashboardResponse

_INTERVIEW_ENTERED_STATUSES = [
    EmployeeStatus.INTERVIEW_PENDING,
    EmployeeStatus.INTERVIEW_IN_PROGRESS,
    EmployeeStatus.INTERVIEW_COMPLETED,
]
