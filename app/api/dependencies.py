"""
Shared FastAPI dependencies.

This module is the single place where the request pipeline described in the
spec is implemented:

    1. Verify Clerk token.
    2. Get Clerk user ID.
    3. Get internal user.
    4. Get company.
    5. Check role.
    6. (endpoint) Execute company-scoped query.
    7. (endpoint) Return response.

Every protected endpoint should depend on `get_current_user` (or one of the
role-specific wrappers below) rather than reading headers itself. This keeps
authorization logic in exactly one place instead of scattered across
endpoints.
"""
from __future__ import annotations

from fastapi import Depends, Header
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import verify_clerk_token
from app.db.database import get_db
from app.models.user import User, UserRole


def _extract_bearer_token(authorization: str | None) -> str:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise UnauthorizedError("Missing or malformed Authorization header.")
    return authorization.split(" ", 1)[1].strip()


def get_current_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User:
    """
    Resolve the fully-authenticated + authorized internal user for this
    request. This is the dependency almost every endpoint should use.
