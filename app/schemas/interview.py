"""Pydantic schemas for the employee interview flow (Phase 6)."""
from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel

from app.models.campaign_employee import CampaignInterviewStatus
from app.models.interview_session import InterviewSessionStatus


class CampaignSummary(BaseModel):
    id: uuid.UUID
    name: str
    description: str | None
    instructions: str | None
    start_at: datetime
    end_at: datetime


class InterviewSessionSummary(BaseModel):
    id: uuid.UUID
    status: InterviewSessionStatus
    started_at: datetime | None
    completed_at: datetime | None


class EmployeeInterviewResponse(BaseModel):
    """
    GET /api/v1/employee/interview
