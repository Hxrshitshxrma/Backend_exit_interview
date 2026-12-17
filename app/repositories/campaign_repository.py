"""Data-access layer for campaigns and campaign_employees."""
from __future__ import annotations

import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.campaign import Campaign, CampaignStatus
from app.models.campaign_employee import CampaignEmployee


def get_by_id(db: Session, company_id: uuid.UUID, campaign_id: uuid.UUID) -> Campaign | None:
    stmt = (
        select(Campaign)
        .options(selectinload(Campaign.assignments))
        .where(Campaign.company_id == company_id, Campaign.id == campaign_id)
    )
    return db.execute(stmt).scalar_one_or_none()


def list_paginated(
    db: Session,
    company_id: uuid.UUID,
    *,
    status: CampaignStatus | None,
    page: int,
    limit: int,
) -> tuple[list[Campaign], int]:
    stmt = select(Campaign).where(Campaign.company_id == company_id)
    count_stmt = select(func.count()).select_from(Campaign).where(Campaign.company_id == company_id)

    if status:
        stmt = stmt.where(Campaign.status == status)
        count_stmt = count_stmt.where(Campaign.status == status)

    total = db.execute(count_stmt).scalar_one()
