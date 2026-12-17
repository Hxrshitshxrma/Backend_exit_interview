"""
Parses uploaded employee files (.xlsx, .xls, .csv, .pdf) into a uniform list
of raw row dicts with canonical keys:

    name, email, employee_id, department, designation, last_working_date

Header matching is case-insensitive and tolerant of the human-friendly
column names HR is likely to use in a spreadsheet (e.g. "Employee ID",
"Last Working Date"). Values are NOT validated here — validation (required
fields, email format, date parsing, duplicates) happens in import_service.
This module's only job is turning bytes into raw strings per row.
"""
from __future__ import annotations

import csv
import io
from typing import Any

from app.core.exceptions import ImportValidationFailedError

_HEADER_ALIASES: dict[str, str] = {
    "name": "name",
    "full name": "name",
    "employee name": "name",
    "email": "email",
    "email address": "email",
    "employee id": "employee_id",
    "employeeid": "employee_id",
    "emp id": "employee_id",
    "emp_id": "employee_id",
    "id": "employee_id",
    "department": "department",
    "dept": "department",
    "designation": "designation",
    "title": "designation",
    "job title": "designation",
    "last working date": "last_working_date",
    "last_working_date": "last_working_date",
    "lwd": "last_working_date",
    "exit date": "last_working_date",
}

CANONICAL_FIELDS = ("name", "email", "employee_id", "department", "designation", "last_working_date")


def _normalize_header(raw_header: str) -> str | None:
    key = raw_header.strip().lower()
    return _HEADER_ALIASES.get(key)


def _remap_row(raw_row: dict[str, Any], header_map: dict[str, str]) -> dict[str, Any]:
    remapped: dict[str, Any] = {field: None for field in CANONICAL_FIELDS}
    for raw_key, canonical in header_map.items():
        value = raw_row.get(raw_key)
        if value is None:
            continue
        # pandas may parse date-like Excel cells into Timestamp/datetime
        # objects rather than plain strings — normalize those to ISO date
        # strings so downstream date parsing (which expects strings) works
        # the same regardless of source format.
        if hasattr(value, "strftime"):
            value = value.strftime("%Y-%m-%d")
        else:
            value = str(value).strip()
            if value.lower() == "nan":
                value = ""
        remapped[canonical] = value if value != "" else None
    return remapped


def _build_header_map(raw_headers: list[str]) -> dict[str, str]:
    header_map: dict[str, str] = {}
    for raw_header in raw_headers:
        canonical = _normalize_header(str(raw_header))
        if canonical:
            header_map[raw_header] = canonical
    missing = set(("name", "email", "employee_id")) - set(header_map.values())
    if missing:
        raise ImportValidationFailedError(
            "The uploaded file is missing required column(s): " + ", ".join(sorted(missing))
        )
    return header_map
