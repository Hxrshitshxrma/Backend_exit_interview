"""
Row-level validation for employee import.

Runs after `import_parsers` has turned the file into raw string rows.
Each row is checked independently, but duplicate detection is necessarily
stateful across the whole file (and against the existing `employees`
table for the company).
"""
from __future__ import annotations

import re
import uuid
from datetime import date, datetime
from typing import Any

from sqlalchemy.orm import Session

from app.repositories import employee_repository as repo
from app.schemas.employee_import import ImportErrorItem

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

_DATE_FORMATS = ("%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d")


def _parse_date(value: str) -> date | None:
    for fmt in _DATE_FORMATS:
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    return None


def validate_rows(
    db: Session, company_id: uuid.UUID, raw_rows: list[dict[str, Any]]
) -> tuple[list[dict[str, Any]], list[ImportErrorItem]]:
    """
    Returns (valid_rows, errors). `valid_rows` are plain dicts ready to be
    staged on the EmployeeImport record — NOT yet Employee ORM objects and
    NOT yet committed anywhere.
    """
    errors: list[ImportErrorItem] = []
    valid_rows: list[dict[str, Any]] = []
