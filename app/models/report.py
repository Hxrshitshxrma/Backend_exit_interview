"""
Report = a generated exit-interview report (PDF or Excel), scoped either to
one campaign or to the whole company.

The generated file bytes themselves are NOT persisted in Postgres — this
row is metadata (who requested it, when, in what format, and whether it
succeeded). The actual content is deterministically rebuilt from current
aggregate data at download time (see `app/services/report_service.py`),
and best-effort archived to Cloudinary as a private/authenticated resource
for audit purposes, matching the same pattern used for import file
archival in Phase 3.
"""
from __future__ import annotations

import enum
import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum as SAEnum, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    pass


class ReportFormat(str, enum.Enum):
    PDF = "PDF"
    EXCEL = "EXCEL"
