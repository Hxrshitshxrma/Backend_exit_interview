# Deployment Guide

This backend is a stateless FastAPI container plus a Neon Postgres
database — it deploys cleanly to any container platform. This guide
covers AWS, since that's the most common target, but nothing here is
AWS-specific at the application layer.

**Note on AWS App Runner**: as of April 30, 2026, AWS App Runner no
longer accepts new customers (existing App Runner customers are
unaffected). AWS's official recommendation for new deployments is
**Amazon ECS Express Mode** — the same "point at a container image, get
a running HTTPS service" simplicity App Runner offered, built on top of
standard ECS/Fargate. That's Option A below. If you already have an AWS
account with an existing App Runner service, it still works exactly as
before and you can skip straight to Option B or C.

## Prerequisites

- A Neon Postgres project (or any Postgres 14+) — `DATABASE_URL`
- A Clerk application configured for both HR and employee users —
  `CLERK_JWKS_URL`, `CLERK_ISSUER`
- Cloudinary account (optional but recommended) — `CLOUDINARY_*`
- An email provider (Resend/SendGrid/SES) for anything beyond local `console` logging
- A generated `AI_INTERNAL_WEBHOOK_SECRET` (e.g. `openssl rand -hex 32`) shared with whoever operates the AI Interview service
- A generated `SECRET_KEY`

The app **refuses to start** in `APP_ENV=production` if any of the above
critical values are missing or left as placeholders — see
`app/core/config.py::validate_production_config`. This is intentional:
better a failed deploy than a running server no client can authenticate
against.

## Option A — Amazon ECS Express Mode (simplest, recommended)
