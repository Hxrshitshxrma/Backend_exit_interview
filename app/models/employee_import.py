"""
Employee bulk import.

Per the spec: "Do NOT insert invalid records during the validation stage."
So an import goes through two distinct steps:

  1. POST /hr/employees/import — parse + validate the uploaded file
     synchronously, store the *validated* candidate rows on this record
     (`parsed_valid_rows`), and report per-row errors. Nothing is written
     to the `employees` table yet.
  2. POST /hr/employees/imports/{id}/confirm — re-checks the staged rows
     against the current state of `employees` (another import may have
     landed in between) and actually creates the employee records.
"""
from __future__ import annotations

import enum
import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import DateTime, Enum as SAEnum, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import JSONB, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    pass


class ImportStatus(str, enum.Enum):
    VALIDATED = "VALIDATED"       # parsed + validated, awaiting confirmation
    CONFIRMED = "CONFIRMED"       # employees created (fully or partially)
    FAILED = "FAILED"             # file could not be parsed at all


class EmployeeImport(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "employee_imports"

    company_id: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True
    )
    uploaded_by: Mapped[uuid.UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
