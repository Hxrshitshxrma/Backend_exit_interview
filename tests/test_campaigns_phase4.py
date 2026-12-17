from datetime import datetime, timedelta, timezone

from tests.conftest import create_employee, register_hr


def _iso(dt: datetime) -> str:
    return dt.isoformat()


def test_create_campaign_with_valid_schedule_and_employees(client, mock_clerk_user):
    headers = register_hr(client, mock_clerk_user, "clerk_camp_1", "Alpha Inc", "hr@alpha.com")
    emp = create_employee(client, headers, employee_id="A1", email="a1@alpha.com")

    now = datetime.now(timezone.utc)
    payload = {
        "name": "Q3 Exit Interviews",
        "description": "Standard exit interview campaign",
        "instructions": "Please answer honestly.",
        "start_at": _iso(now + timedelta(hours=1)),
        "end_at": _iso(now + timedelta(days=7)),
        "employee_ids": [emp["id"]],
    }
    response = client.post("/api/v1/hr/campaigns", json=payload, headers=headers)
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["status"] == "SCHEDULED"
    assert body["employee_count"] == 1


def test_create_campaign_with_invalid_schedule_rejected(client, mock_clerk_user):
    headers = register_hr(client, mock_clerk_user, "clerk_camp_2", "Beta Inc", "hr@beta.com")
    now = datetime.now(timezone.utc)
    payload = {
        "name": "Bad Campaign",
        "start_at": _iso(now + timedelta(days=7)),
        "end_at": _iso(now + timedelta(hours=1)),  # end before start
        "employee_ids": [],
    }
    response = client.post("/api/v1/hr/campaigns", json=payload, headers=headers)
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "CAMPAIGN_INVALID_SCHEDULE"
