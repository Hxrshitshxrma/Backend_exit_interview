"""
Exit Interview Platform — FastAPI application entrypoint.

Run locally with:
    uvicorn app.main:app --reload

See /docs for interactive OpenAPI documentation once running.
"""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from app.core.config import settings, validate_production_config
from app.core.exceptions import AppError, ErrorCode
from app.core.middleware import RateLimitMiddleware, SecurityHeadersMiddleware

logging.basicConfig(level=logging.INFO if not settings.DEBUG else logging.DEBUG)
logger = logging.getLogger("exit_interview_platform")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Fail fast rather than serve traffic with insecure/incomplete config —
    # only enforced when APP_ENV=="production"; see config.py.
    validate_production_config(settings)
    logger.info("Starting %s (env=%s)", settings.APP_NAME, settings.APP_ENV)
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    description=(
        "Backend platform API for the Exit Interview Platform. Consumed by a "
        "separately-built frontend. All endpoints are namespaced under "
        f"{settings.API_V1_PREFIX}."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)
