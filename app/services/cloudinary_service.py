"""
Cloudinary file storage abstraction.

Employee/HR data is sensitive, so nothing uploaded through this service is
ever a public/unsigned resource — everything uses `type="authenticated"`
and access happens only through short-lived signed URLs generated here on
the backend. The Cloudinary API secret never leaves this process.

If Cloudinary isn't configured (e.g. local development without real
credentials), every method degrades gracefully to a no-op / None instead of
raising, so the rest of the import flow (which only *optionally* archives
the original file) keeps working without it.
"""
from __future__ import annotations

import io
import logging
from typing import BinaryIO

from app.core.config import settings

logger = logging.getLogger(__name__)

_configured = False


def _ensure_configured() -> bool:
    """Lazily configure the Cloudinary SDK. Returns False if not set up."""
    global _configured
    if not settings.CLOUDINARY_CLOUD_NAME or not settings.CLOUDINARY_API_KEY or not settings.CLOUDINARY_API_SECRET:
        return False
    if not _configured:
        import cloudinary

        cloudinary.config(
            cloud_name=settings.CLOUDINARY_CLOUD_NAME,
            api_key=settings.CLOUDINARY_API_KEY,
            api_secret=settings.CLOUDINARY_API_SECRET,
            secure=True,
        )
        _configured = True
    return True
