# API Contract — Exit Interview Platform

Base URL: `VITE_API_BASE_URL` (e.g. `https://api.example.com`)
All endpoints are prefixed with `/api/v1`.
Every authenticated request must send `Authorization: Bearer <Clerk token>`.

Full interactive docs are always available at `/docs` once the backend is
running — this file is the human-readable summary kept in sync with it.

## Status legend
✅ implemented · ⏳ planned (later phase)

## Auth / current user

| Method | Path | Status | Notes |
|---|---|---|---|
| GET | `/api/v1/me` | ✅ Phase 1 | Returns `{id, clerk_user_id, role, company_id, name, email}` |
| POST | `/api/v1/auth/register-company` | ✅ Phase 1 | One-time: creates a Company + first HR_ADMIN for a new Clerk identity. Body: `{company_name, name, email}`. 409 if already provisioned. |

## HR dashboard

| Method | Path | Status | Notes |
|---|---|---|---|
| GET | `/api/v1/hr/dashboard` | ✅ Phase 2 | `total_interviews`/`completed`/`pending` are currently derived from `Employee.status` since `interview_sessions` doesn't exist until Phase 6 — shape is stable, values sharpen later. `expired_interviews` and `active_campaigns` are `0` until Phase 4. |

## Employees

| Method | Path | Status | Notes |
|---|---|---|---|
| GET | `/api/v1/hr/employees` | ✅ Phase 2 | Query params: `search`, `department`, `status`, `page`, `limit` |
| GET | `/api/v1/hr/employees/{employee_id}` | ✅ Phase 2 | 404 (not 403) if the employee belongs to another company |
| POST | `/api/v1/hr/employees` | ✅ Phase 2 | 409 on duplicate `employee_id` or `email` within the same company |
| PUT | `/api/v1/hr/employees/{employee_id}` | ✅ Phase 2 | Partial update — only supplied fields change |
| DELETE | `/api/v1/hr/employees/{employee_id}` | ✅ Phase 2 | Returns 204 |

## Employee import

| Method | Path | Status | Notes |
|---|---|---|---|
| POST | `/api/v1/hr/employees/import` | ✅ Phase 3 | Multipart upload (`file`), `.xlsx`/`.xls`/`.csv`/`.pdf`. Validates synchronously; creates **nothing** yet. Returns `{import_id, total_rows, valid_rows, invalid_rows, errors[]}`. |
| GET | `/api/v1/hr/employees/imports/{import_id}` | ✅ Phase 3 | Full detail incl. all row errors |
| POST | `/api/v1/hr/employees/imports/{import_id}/confirm` | ✅ Phase 3 | Creates employees from the staged valid rows. Re-checks for conflicts introduced since validation and skips (not fails) those. Returns `{import_id, created_count, skipped_count, errors[]}`. 409 if already confirmed. |
