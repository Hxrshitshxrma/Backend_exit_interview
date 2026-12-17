"""
Employee invitation tokens.

An employee doesn't self-register: HR creates their `Employee` row (or
imports it), then an invitation email carries a single-use, expiring token
that — once redeemed via POST /api/v1/auth/employee-access alongside a
freshly-authenticated Clerk identity — creates the `User` row (role=
EMPLOYEE) linking that Clerk identity to this specific employee. This is
the "secure invitation token" approach the spec asks for instead of
plaintext passwords.

Only the SHA-256 hash of the token is stored, exactly like a password-reset
token: a database leak alone can never be used to redeem an invitation.
"""
from __future__ import annotations

import enum
import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum as SAEnum, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base
from app.models.mixins import TimestampMixin, UUIDPrimaryKeyMixin

if TYPE_CHECKING:
    pass


class InvitationTokenStatus(str, enum.Enum):
    PENDING = "PENDING"
    ACCEPTED = "ACCEPTED"
    EXPIRED = "EXPIRED"
    REVOKED = "REVOKED"
