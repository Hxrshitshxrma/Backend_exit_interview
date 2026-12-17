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

    second = _create_employee(client, headers, employee_id="EMP100", email="b@beta.com")
    assert second.status_code == 409
    assert second.json()["error"]["code"] == "CONFLICT"


def test_same_employee_code_allowed_across_different_companies(client, mock_clerk_user):
    headers_a = register_hr(client, mock_clerk_user, "clerk_hr_3a", "Gamma LLC", "hr@gamma.com")
    created_a = _create_employee(client, headers_a, employee_id="EMP001", email="a@gamma.com")
    assert created_a.status_code == 201

    headers_b = register_hr(client, mock_clerk_user, "clerk_hr_3b", "Delta LLC", "hr@delta.com")
    created_b = _create_employee(client, headers_b, employee_id="EMP001", email="a@delta.com")
    assert created_b.status_code == 201


def test_employee_update_and_delete(client, mock_clerk_user):
    headers = register_hr(client, mock_clerk_user, "clerk_hr_4", "Epsilon Co", "hr4@epsilon.com")
    created = _create_employee(client, headers, employee_id="EMP200", email="c@epsilon.com").json()

    updated = client.put(
        f"/api/v1/hr/employees/{created['id']}",
        json={"department": "Marketing", "status": "INTERVIEW_PENDING"},
        headers=headers,
    )
    assert updated.status_code == 200
    assert updated.json()["department"] == "Marketing"
    assert updated.json()["status"] == "INTERVIEW_PENDING"
    # Untouched fields survive the partial update.
    assert updated.json()["name"] == "Alice Example"

    deleted = client.delete(f"/api/v1/hr/employees/{created['id']}", headers=headers)
    assert deleted.status_code == 204

    gone = client.get(f"/api/v1/hr/employees/{created['id']}", headers=headers)
    assert gone.status_code == 404
