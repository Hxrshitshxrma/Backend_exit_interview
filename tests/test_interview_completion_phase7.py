from datetime import datetime, timedelta, timezone

from tests.conftest import auth_header, create_employee, register_hr


def _iso(dt: datetime) -> str:
    return dt.isoformat()


def _capture_invitation_token(monkeypatch):
    captured_urls = []

    def _capture(to_email, employee_name, campaign_name, access_url):
        from app.services.email_service import EmailSendResult

        captured_urls.append(access_url)
        return EmailSendResult(success=True, provider_response="captured")

    import app.services.invitation_service as invitation_service_module

    monkeypatch.setattr(invitation_service_module.email_service, "send_invitation", _capture)
    return captured_urls


def _onboard_and_start_interview(client, mock_clerk_user, monkeypatch, *, clerk_hr_id, clerk_employee_id, company_name, hr_email, employee_email):
    headers = register_hr(client, mock_clerk_user, clerk_hr_id, company_name, hr_email)
    emp = create_employee(client, headers, employee_id="E1", email=employee_email)

    now = datetime.now(timezone.utc)
    campaign = client.post(
        "/api/v1/hr/campaigns",
        json={
            "name": "Completion Test Campaign",
            "start_at": _iso(now - timedelta(minutes=1)),
            "end_at": _iso(now + timedelta(hours=1)),
            "employee_ids": [emp["id"]],
        },
        headers=headers,
    ).json()
