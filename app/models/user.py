"""
Internal application user.

Clerk answers "who is this user?" (identity). This table answers
"what company do they belong to, and what role do they have?"
(authorization). Every authenticated request resolves to exactly one row
here via clerk_user_id — see app/api/dependencies.py.
"""
from __future__ import annotations

import enum
import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Enum as SAEnum
from sqlalchemy import ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.company import Company


class UserRole(str, enum.Enum):
    """
    Kept extensible: new roles can be added without changing the shape of
    the authorization system, since checks should be based on role
    capability helpers rather than scattered string comparisons.
    """

    HR_ADMIN = "HR_ADMIN"
    HR_USER = "HR_USER"
    EMPLOYEE = "EMPLOYEE"
