"""
Adapter to the EXISTING AI Interview FastAPI service.

This platform never reimplements interview conversation logic — it only
needs to create a session, know its status, and later fetch a result. The
exact request/response shape of the real AI service's API will be
configured separately; this module intentionally does NOT invent
assumptions about it beyond a plausible REST shape, so that shape can be
adjusted here (and only here) once the real contract is known. No caller
outside this module should know or care about the AI service's URL paths.

Dev/stub mode: if AI_INTERVIEW_SERVICE_URL is not configured, every method
returns a synthetic-but-realistic result instead of making a network call.
This is what lets Phase 6 (session creation, access control, status
tracking) be built and tested end-to-end before the real AI service
endpoint is wired up — exactly the same graceful-degradation pattern used
for Cloudinary and the console email provider.
"""
from __future__ import annotations

import logging
import uuid
from dataclasses import dataclass

import httpx

from app.core.config import settings
from app.core.exceptions import AIServiceError

logger = logging.getLogger(__name__)


@dataclass
class AISessionHandle:
    ai_session_id: str
    interview_url: str | None


@dataclass
class AISessionStatus:
    ai_session_id: str
    status: str  # raw status string as reported by the AI service
    is_completed: bool
