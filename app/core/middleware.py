"""
Cross-cutting HTTP middleware: security headers and a lightweight rate
limiter for the handful of unauthenticated/identity-bootstrapping
endpoints that are realistic brute-force targets.

Rate limiting note: this is an in-process, in-memory sliding window. It
protects a single instance correctly but does NOT share state across
multiple instances/replicas — a production deployment running more than
one instance behind a load balancer needs a shared store (Redis) instead.
Documented here rather than silently pretending this is production-grade
distributed rate limiting.
"""
from __future__ import annotations

import time
from collections import defaultdict, deque

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from app.core.config import settings

_SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "geolocation=(), microphone=(), camera=()",
}

