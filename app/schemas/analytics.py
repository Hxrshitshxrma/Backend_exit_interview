"""
Pydantic schemas for GET /api/v1/hr/analytics.

Per spec section 26 (Data Privacy): every field here is an aggregate
(count, average, or frequency-ranked list) — nothing here is traceable to
a single employee's individual response.
"""
from __future__ import annotations

from pydantic import BaseModel


class DepartmentParticipation(BaseModel):
    department: str
    assigned_count: int
    completed_count: int
    participation_rate: float  # percentage 0-100


class DepartmentSatisfaction(BaseModel):
    department: str
    average_satisfaction: float | None
    response_count: int
