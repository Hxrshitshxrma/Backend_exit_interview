"""
Campaign = a scheduled window during which a set of employees are invited to
complete their exit interview.

Status is mostly server-computed from `start_at`/`end_at` and completion
state (see `app/services/campaign_service.py::refresh_status`) rather than
freely settable — the one exception is `CANCELLED`, which is always a
manual HR action. This matches the spec's rule that scheduling decisions
must use server-side time, never the frontend's clock or a client-supplied
status value.
"""
from __future__ import annotations

import enum
import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum as SAEnum, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    from app.models.campaign_employee import CampaignEmployee


class CampaignStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    SCHEDULED = "SCHEDULED"
    ACTIVE = "ACTIVE"
    COMPLETED = "COMPLETED"
    EXPIRED = "EXPIRED"
    CANCELLED = "CANCELLED"
