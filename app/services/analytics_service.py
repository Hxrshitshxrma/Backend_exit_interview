"""
HR analytics aggregation.

Data minimization rule (spec section 26): `key_comments` only ever contains
a small number of short summary snippets, and ONLY once there are enough
completed interviews in the company that no single comment could be
attributed to one departing employee. Below that threshold the list is
empty rather than showing "the one comment we have" — which would be
trivially attributable in a small company/department.
"""
from __future__ import annotations

import uuid
from collections import Counter

from sqlalchemy.orm import Session

from app.repositories import analytics_repository as repo
from app.schemas.analytics import (
    AnalyticsResponse,
    DepartmentParticipation,
    DepartmentSatisfaction,
    FrequencyItem,
)

_MIN_RESULTS_FOR_KEY_COMMENTS = 3
_MAX_KEY_COMMENTS = 5
_MAX_FREQUENCY_ITEMS = 10


def _top_frequencies(items: list[str], limit: int = _MAX_FREQUENCY_ITEMS) -> list[FrequencyItem]:
    counter = Counter(i.strip() for i in items if i and i.strip())
    return [FrequencyItem(label=label, count=count) for label, count in counter.most_common(limit)]
