"""
Employee import orchestration.

    validate_and_stage_import()  ->  POST /hr/employees/import
    confirm_import()             ->  POST /hr/employees/imports/{id}/confirm
    get_import_or_404()          ->  GET  /hr/employees/imports/{id}
"""
from __future__ import annotations

import logging
import os
import uuid
from datetime import date, datetime, timezone

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import ConflictError, FileTooLargeError, NotFoundError, UnsupportedFileTypeError
from app.models.employee import Employee, EmployeeStatus
from app.models.employee_import import EmployeeImport, EmployeeImportError, ImportStatus
from app.repositories import employee_import_repository as import_repo
from app.repositories import employee_repository as employee_repo
from app.schemas.employee_import import ImportErrorItem
from app.services import cloudinary_service
from app.services import audit_service
from app.services.audit_service import AuditAction
from app.services.import_parsers import parse_employee_file
from app.services.import_validation import validate_rows

logger = logging.getLogger(__name__)


def _validate_upload_constraints(filename: str, size_bytes: int) -> str:
    extension = os.path.splitext(filename)[1].lower()
    if extension not in settings.allowed_import_extensions_list:
        raise UnsupportedFileTypeError(
            f"'{extension or 'unknown'}' files are not supported. "
            f"Allowed types: {', '.join(settings.allowed_import_extensions_list)}."
        )

    max_bytes = settings.MAX_IMPORT_FILE_SIZE_MB * 1024 * 1024
    if size_bytes > max_bytes:
        raise FileTooLargeError(
            f"File exceeds the {settings.MAX_IMPORT_FILE_SIZE_MB}MB limit."
        )
    return extension


def validate_and_stage_import(
    db: Session,
    company_id: uuid.UUID,
    uploaded_by_user_id: uuid.UUID,
    filename: str,
    file_bytes: bytes,
) -> EmployeeImport:
    extension = _validate_upload_constraints(filename, len(file_bytes))

    # Parsing errors (corrupt file, missing required columns, empty file)
    # propagate as ImportValidationFailedError — no import record is
    # created for a file we couldn't even read.
    raw_rows = parse_employee_file(file_bytes, extension)

    valid_rows, errors = validate_rows(db, company_id, raw_rows)

    status_value = ImportStatus.VALIDATED if raw_rows else ImportStatus.FAILED

    employee_import = EmployeeImport(
        id=uuid.uuid4(),
        company_id=company_id,
        uploaded_by=uploaded_by_user_id,
        file_name=filename,
        file_extension=extension,
        status=status_value,
        total_rows=len(raw_rows),
        valid_rows=len(valid_rows),
        invalid_rows=len(raw_rows) - len(valid_rows),
        parsed_valid_rows=valid_rows,
    )
