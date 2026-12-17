"""
Employee = an application entity representing a departing employee, created
by HR (manually or via bulk import) ahead of that person ever logging in.

A Clerk-authenticated employee identity is linked back to a row here via
`users.employee_id` (see models/user.py) once they access their portal —
but the employee record itself exists independently of any login.
"""
from __future__ import annotations

import enum
import uuid
from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import Date, Enum as SAEnum, ForeignKey, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.company import Company


class EmployeeStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    INVITED = "INVITED"
    INTERVIEW_PENDING = "INTERVIEW_PENDING"
    INTERVIEW_IN_PROGRESS = "INTERVIEW_IN_PROGRESS"
    INTERVIEW_COMPLETED = "INTERVIEW_COMPLETED"
    DISABLED = "DISABLED"

