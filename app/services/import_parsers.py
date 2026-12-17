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
