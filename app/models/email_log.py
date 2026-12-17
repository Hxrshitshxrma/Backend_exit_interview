"""
Every email the platform sends (via any provider) gets a row here — this is
what the spec's "Create email logs" requirement for invitations/reminders
maps to, and doubles as the audit trail for "was this employee actually
emailed?" support questions.
"""
from __future__ import annotations

import enum
import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Enum as SAEnum, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    pass


class EmailType(str, enum.Enum):
    INVITATION = "INVITATION"
    REMINDER = "REMINDER"
    COMPLETION_CONFIRMATION = "COMPLETION_CONFIRMATION"
    HR_NOTIFICATION = "HR_NOTIFICATION"
