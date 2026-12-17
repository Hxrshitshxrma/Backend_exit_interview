"""
Clerk authentication verification.

Clerk answers "who is this user?". This module is ONLY responsible for
cryptographically verifying the bearer token issued by Clerk and extracting
the Clerk user id + claims from it. It does NOT know about roles or
companies — that mapping lives in our own `users` table and is resolved in
`api/dependencies.py`.

We verify using Clerk's JWKS endpoint (recommended, works with key rotation).
As a fallback for local/dev setups, a single static PEM public key
(CLERK_JWT_KEY) can be used instead.
"""
from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

import httpx
import jwt
from jwt import PyJWKClient

from app.core.config import settings
from app.core.exceptions import UnauthorizedError

_jwk_client: PyJWKClient | None = None


def _get_jwk_client() -> PyJWKClient:
    global _jwk_client
    if _jwk_client is None:
        if not settings.CLERK_JWKS_URL:
            raise UnauthorizedError("Authentication is not configured (missing CLERK_JWKS_URL).")
        _jwk_client = PyJWKClient(settings.CLERK_JWKS_URL)
    return _jwk_client


@dataclass
class ClerkClaims:
    """Decoded, verified claims from a Clerk session token."""

    clerk_user_id: str
    email: str | None
    raw: dict[str, Any]


def verify_clerk_token(token: str) -> ClerkClaims:
    """
    Verify a Clerk-issued JWT (session token) and return its claims.

    Raises UnauthorizedError if the token is missing, malformed, expired,
    or fails signature/issuer/audience verification.
    """
    if not token:
        raise UnauthorizedError("Missing authentication token.")

    decode_kwargs: dict[str, Any] = {
        "algorithms": ["RS256"],
        "options": {"require": ["exp", "iat", "sub"]},
    }
    if settings.CLERK_ISSUER:
        decode_kwargs["issuer"] = settings.CLERK_ISSUER
    if settings.CLERK_AUDIENCE:
        decode_kwargs["audience"] = settings.CLERK_AUDIENCE

    try:
        if settings.CLERK_JWKS_URL:
            signing_key = _get_jwk_client().get_signing_key_from_jwt(token).key
        elif settings.CLERK_JWT_KEY:
            signing_key = settings.CLERK_JWT_KEY
        else:
            raise UnauthorizedError(
                "Authentication is not configured (missing CLERK_JWKS_URL or CLERK_JWT_KEY)."
            )
