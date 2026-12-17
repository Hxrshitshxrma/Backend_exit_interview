"""
Centralized application configuration.

All configuration is loaded from environment variables so the same codebase
can run locally, in Docker, or on AWS without code changes. Nothing sensitive
is ever hardcoded here.
"""
from functools import lru_cache
from typing import List

from pydantic import AnyHttpUrl, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # ------------------------------------------------------------------
    # App
    # ------------------------------------------------------------------
    APP_NAME: str = "Exit Interview Platform API"
    APP_ENV: str = "development"  # development | staging | production
    API_V1_PREFIX: str = "/api/v1"
    DEBUG: bool = False

    # ------------------------------------------------------------------
    # Database (Neon PostgreSQL)
    # ------------------------------------------------------------------
    DATABASE_URL: str = "postgresql+psycopg://user:password@localhost:5432/exit_interview"
    DATABASE_POOL_SIZE: int = 5
    DATABASE_MAX_OVERFLOW: int = 10
    DATABASE_ECHO: bool = False

    # ------------------------------------------------------------------
    # Clerk Authentication
    # ------------------------------------------------------------------
    CLERK_SECRET_KEY: str = ""
    CLERK_JWT_KEY: str = ""  # PEM public key, or JWKS is fetched via CLERK_JWKS_URL
    CLERK_JWKS_URL: str = ""  # e.g. https://<your-domain>.clerk.accounts.dev/.well-known/jwks.json
    CLERK_ISSUER: str = ""  # e.g. https://<your-domain>.clerk.accounts.dev
    CLERK_AUDIENCE: str = ""
