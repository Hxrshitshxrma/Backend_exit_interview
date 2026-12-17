"""Campaign management endpoints. Invitations/reminders are in this same
router since they're campaign sub-resources — see the bottom of this file."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.dependencies import TenantContext, get_tenant_context, require_hr
from app.db.database import get_db
from app.models.campaign import CampaignStatus
from app.models.user import User
from app.schemas.campaign import (
    CampaignCreateRequest,
    CampaignDetailResponse,
    CampaignResponse,
    CampaignUpdateRequest,
)
from app.schemas.common import PaginatedResponse
from app.schemas.invitation import BulkEmailResponse, InvitationSendRequest, ReminderSendRequest
from app.services import campaign_service, invitation_service

router = APIRouter(prefix="/hr/campaigns", tags=["campaigns"], dependencies=[Depends(require_hr)])


def _to_response(campaign) -> CampaignResponse:
    invited = sum(1 for a in campaign.assignments if a.invitation_status.value == "SENT")
    completed = sum(1 for a in campaign.assignments if a.interview_status.value == "COMPLETED")
    return CampaignResponse(
        id=campaign.id,
        company_id=campaign.company_id,
        name=campaign.name,
        description=campaign.description,
        instructions=campaign.instructions,
        start_at=campaign.start_at,
        end_at=campaign.end_at,
        status=campaign.status,
        created_by=campaign.created_by,
        created_at=campaign.created_at,
        updated_at=campaign.updated_at,
        employee_count=len(campaign.assignments),
        invited_count=invited,
        completed_count=completed,
    )
