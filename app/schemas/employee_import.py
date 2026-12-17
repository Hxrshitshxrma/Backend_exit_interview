"""Pydantic schemas for employee bulk import."""
from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.employee_import import ImportStatus


class ImportErrorItem(BaseModel):
    row: int
    field: str
    message: str


class ImportValidationResponse(BaseModel):
    """Response for POST /api/v1/hr/employees/import."""

    import_id: uuid.UUID
    total_rows: int
    valid_rows: int
    invalid_rows: int
    errors: list[ImportErrorItem]
