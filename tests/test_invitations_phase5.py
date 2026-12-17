from datetime import datetime, timedelta, timezone

from tests.conftest import auth_header, create_employee, register_hr


def _iso(dt: datetime) -> str:
    return dt.isoformat()


def _create_active_campaign(client, headers, employee_ids):
    now = datetime.now(timezone.utc)
    payload = {
        "name": "Invitation Test Campaign",
        "start_at": _iso(now - timedelta(minutes=1)),
        "end_at": _iso(now + timedelta(days=7)),
        "employee_ids": employee_ids,
    }
    return client.post("/api/v1/hr/campaigns", json=payload, headers=headers).json()


def test_send_invitations_updates_status_and_logs_email(client, mock_clerk_user):
    headers = register_hr(client, mock_clerk_user, "clerk_inv_1", "Nova Inc", "hr@nova.com")
    emp = create_employee(client, headers, employee_id="N1", email="n1@nova.com")
    campaign = _create_active_campaign(client, headers, [emp["id"]])

    response = client.post(f"/api/v1/hr/campaigns/{campaign['id']}/invitations", json={}, headers=headers)
    assert response.status_code == 200
    body = response.json()
    assert body["sent_count"] == 1
    assert body["failed_count"] == 0
    assert body["results"][0]["status"] == "SENT"

    detail = client.get(f"/api/v1/hr/campaigns/{campaign['id']}", headers=headers).json()
    assert detail["assignments"][0]["invitation_status"] == "SENT"
    assert detail["invited_count"] == 1

    employee_detail = client.get(f"/api/v1/hr/employees/{emp['id']}", headers=headers).json()
    assert employee_detail["status"] == "INVITED"


def test_invitations_skip_already_invited_by_default(client, mock_clerk_user):
    headers = register_hr(client, mock_clerk_user, "clerk_inv_2", "Orbit Inc", "hr@orbit.com")
    emp = create_employee(client, headers, employee_id="O1", email="o1@orbit.com")
    campaign = _create_active_campaign(client, headers, [emp["id"]])
