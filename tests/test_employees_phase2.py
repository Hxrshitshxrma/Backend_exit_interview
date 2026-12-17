from tests.conftest import auth_header, create_employee_user, register_hr


def _create_employee(client, headers, **overrides):
    payload = {
        "name": "Alice Example",
        "email": "alice@example.com",
        "employee_id": "EMP001",
        "department": "Engineering",
        "designation": "Senior Engineer",
        "last_working_date": "2026-09-30",
    }
    payload.update(overrides)
    return client.post("/api/v1/hr/employees", json=payload, headers=headers)


def test_hr_can_create_and_get_employee(client, mock_clerk_user):
    headers = register_hr(client, mock_clerk_user, "clerk_hr_1", "Acme Corp", "hr1@acme.com")

    created = _create_employee(client, headers)
    assert created.status_code == 201
    body = created.json()
    assert body["name"] == "Alice Example"
    assert body["status"] == "ACTIVE"

    fetched = client.get(f"/api/v1/hr/employees/{body['id']}", headers=headers)
    assert fetched.status_code == 200
    assert fetched.json()["email"] == "alice@example.com"


def test_duplicate_employee_code_in_same_company_conflicts(client, mock_clerk_user):
    headers = register_hr(client, mock_clerk_user, "clerk_hr_2", "Beta Inc", "hr2@beta.com")

    first = _create_employee(client, headers, employee_id="EMP100", email="a@beta.com")
    assert first.status_code == 201
