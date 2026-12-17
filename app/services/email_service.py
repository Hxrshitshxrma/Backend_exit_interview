"""
Email sending abstraction.

Business logic (invitation_service, and later the completion webhook) calls
only the conceptual methods below and never touches a provider SDK
directly, so swapping EMAIL_PROVIDER later requires no changes outside this
file.

The default provider, "console", just logs the email — this is what lets
local development and the test suite exercise the full invitation/reminder
flow without needing a real Resend/SendGrid/SES account.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass

from app.core.config import settings

logger = logging.getLogger(__name__)


@dataclass
class EmailSendResult:
    success: bool
    provider_response: str


def _send_raw(to_email: str, subject: str, body: str) -> EmailSendResult:
    provider = settings.EMAIL_PROVIDER

    if provider == "console":
        logger.info("[console email] to=%s subject=%s\n%s", to_email, subject, body)
        return EmailSendResult(success=True, provider_response="console:logged")

    if provider == "resend":
        return _send_via_resend(to_email, subject, body)
    if provider == "sendgrid":
        return _send_via_sendgrid(to_email, subject, body)
    if provider == "ses":
        return _send_via_ses(to_email, subject, body)
