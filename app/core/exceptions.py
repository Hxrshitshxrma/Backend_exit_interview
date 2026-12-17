"""
Application exceptions and standardized error codes.

Every error returned by the API follows this shape:

    {
      "error": {
        "code": "INTERVIEW_NOT_AVAILABLE",
        "message": "Your interview is not currently available."
      }
    }

Raise `AppError` (or a subclass) anywhere in business logic / services and the
global exception handler registered in main.py will convert it to the
standardized response with the right HTTP status code.
"""
from enum import Enum

from fastapi import status


class ErrorCode(str, Enum):
    UNAUTHORIZED = "UNAUTHORIZED"
    FORBIDDEN = "FORBIDDEN"
    NOT_FOUND = "NOT_FOUND"
    VALIDATION_ERROR = "VALIDATION_ERROR"
    CONFLICT = "CONFLICT"
    INTERVIEW_NOT_AVAILABLE = "INTERVIEW_NOT_AVAILABLE"
    INTERVIEW_ALREADY_COMPLETED = "INTERVIEW_ALREADY_COMPLETED"
    CAMPAIGN_EXPIRED = "CAMPAIGN_EXPIRED"
    CAMPAIGN_INVALID_SCHEDULE = "CAMPAIGN_INVALID_SCHEDULE"
    IMPORT_VALIDATION_FAILED = "IMPORT_VALIDATION_FAILED"
    UNSUPPORTED_FILE_TYPE = "UNSUPPORTED_FILE_TYPE"
    FILE_TOO_LARGE = "FILE_TOO_LARGE"
    AI_SERVICE_ERROR = "AI_SERVICE_ERROR"
    RATE_LIMITED = "RATE_LIMITED"
    INTERNAL_ERROR = "INTERNAL_ERROR"


class AppError(Exception):
    """Base application error. Carries an HTTP status + standardized code."""
