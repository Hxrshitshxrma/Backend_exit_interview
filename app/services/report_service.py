"""
Report generation orchestration.

Design choice, documented once here: the Report row is metadata (who
requested it, when, in what format, success/failure) — the file bytes
themselves are regenerated deterministically from current aggregate data
at download time rather than persisted as a DB blob. Generation also
best-effort archives a copy to Cloudinary (private/authenticated) purely
as an audit trail, exactly like the Phase 3 import-file archival pattern;
a Cloudinary outage never blocks generating or downloading a report.
"""
from __future__ import annotations

import logging
import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError, ValidationAppError
from app.models.report import Report, ReportFormat, ReportStatus
from app.repositories import report_repository as repo
from app.schemas.report import ReportGenerateRequest
from app.services import analytics_service, campaign_service, cloudinary_service, report_builder
from app.services import audit_service
from app.services.audit_service import AuditAction

logger = logging.getLogger(__name__)

_CONTENT_TYPES = {
    ReportFormat.PDF: "application/pdf",
    ReportFormat.EXCEL: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
}
_EXTENSIONS = {ReportFormat.PDF: "pdf", ReportFormat.EXCEL: "xlsx"}


def _build_report_bytes(db: Session, company_id: uuid.UUID, campaign_id: uuid.UUID | None, fmt: ReportFormat) -> bytes:
    analytics = analytics_service.get_hr_analytics(db, company_id, campaign_id)

    campaign_meta = None
    scope_label = "Company-wide"
    if campaign_id is not None:
        campaign = campaign_service.get_campaign_or_404(db, company_id, campaign_id)
        campaign_meta = {
            "name": campaign.name,
            "status": campaign.status.value,
            "start_at": campaign.start_at.strftime("%Y-%m-%d"),
            "end_at": campaign.end_at.strftime("%Y-%m-%d"),
        }
        scope_label = campaign.name
