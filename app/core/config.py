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

    # ------------------------------------------------------------------
    # Cloudinary
    # ------------------------------------------------------------------
    CLOUDINARY_CLOUD_NAME: str = ""
    CLOUDINARY_API_KEY: str = ""
    CLOUDINARY_API_SECRET: str = ""

    # ------------------------------------------------------------------
    # Existing AI Interview Bot (separate FastAPI service)
    # ------------------------------------------------------------------
    AI_INTERVIEW_SERVICE_URL: str = ""
    AI_INTERVIEW_SERVICE_API_KEY: str = ""
    AI_INTERVIEW_SERVICE_TIMEOUT_SECONDS: int = 15

    # Shared secret used to authenticate inbound webhook calls FROM the AI
    # service back to this platform (e.g. interview-completed callback).
    AI_INTERNAL_WEBHOOK_SECRET: str = ""

    # ------------------------------------------------------------------
    # Email provider abstraction
    # ------------------------------------------------------------------
    EMAIL_PROVIDER: str = "console"  # console | resend | sendgrid | ses
    EMAIL_API_KEY: str = ""
    EMAIL_FROM_ADDRESS: str = "no-reply@example.com"
    EMAIL_FROM_NAME: str = "Exit Interview Platform"

    # AWS SES specific (only used when EMAIL_PROVIDER=ses)
    AWS_REGION: str = "us-east-1"
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""

    # ------------------------------------------------------------------
    # Frontend / CORS
    # ------------------------------------------------------------------
    FRONTEND_URL: str = "http://localhost:5173"
    ADDITIONAL_CORS_ORIGINS: str = ""  # comma-separated extra origins

    # --- File upload limits ---
    MAX_IMPORT_FILE_SIZE_MB: int = 10
    ALLOWED_IMPORT_EXTENSIONS: str = ".xlsx,.xls,.csv,.pdf"
