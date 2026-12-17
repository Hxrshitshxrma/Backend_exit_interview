import io

from tests.conftest import register_hr

CSV_HEADER = "Name,Email,Employee ID,Department,Designation,Last Working Date\n"


def _csv_file(rows: str, filename: str = "employees.csv"):
    content = (CSV_HEADER + rows).encode("utf-8")
    return {"file": (filename, io.BytesIO(content), "text/csv")}


def test_upload_valid_csv_stages_rows_without_creating_employees(client, mock_clerk_user):
    headers = register_hr(client, mock_clerk_user, "clerk_imp_1", "Nova Inc", "hr@nova.com")

    rows = (
        "Alice Example,alice@nova.com,EMP001,Engineering,SWE,2026-09-30\n"
        "Bob Test,bob@nova.com,EMP002,Sales,Rep,2026-10-15\n"
    )
    response = client.post("/api/v1/hr/employees/import", files=_csv_file(rows), headers=headers)
    assert response.status_code == 200
    body = response.json()
    assert body["total_rows"] == 2
    assert body["valid_rows"] == 2
    assert body["invalid_rows"] == 0
    assert body["errors"] == []

    # Nothing was created yet.
    listing = client.get("/api/v1/hr/employees", headers=headers)
    assert listing.json()["total"] == 0


def test_upload_csv_with_bad_rows_reports_errors_and_still_stages_good_rows(client, mock_clerk_user):
    headers = register_hr(client, mock_clerk_user, "clerk_imp_2", "Orbit LLC", "hr@orbit.com")

    rows = (
        "Alice Example,alice@orbit.com,EMP001,Engineering,SWE,2026-09-30\n"
        ",bademail,EMP001,Engineering,,\n"  # missing name, bad email, duplicate employee_id
        "Carl Good,carl@orbit.com,EMP003,Sales,Rep,not-a-date\n"
    )
    response = client.post("/api/v1/hr/employees/import", files=_csv_file(rows), headers=headers)
    assert response.status_code == 200
    body = response.json()
    assert body["total_rows"] == 3
    assert body["valid_rows"] == 1
    assert body["invalid_rows"] == 2
    fields_with_errors = {e["field"] for e in body["errors"]}
    assert "name" in fields_with_errors
    assert "email" in fields_with_errors
    assert "last_working_date" in fields_with_errors


def test_confirm_import_creates_only_valid_rows(client, mock_clerk_user):
    headers = register_hr(client, mock_clerk_user, "clerk_imp_3", "Pulse Co", "hr@pulse.com")

    rows = (
        "Dana Lee,dana@pulse.com,EMP010,Engineering,SWE,2026-09-30\n"
        "Evan Ray,evan@pulse.com,EMP011,Sales,Rep,2026-10-01\n"
    )
    upload = client.post("/api/v1/hr/employees/import", files=_csv_file(rows), headers=headers)
    import_id = upload.json()["import_id"]

    confirm = client.post(f"/api/v1/hr/employees/imports/{import_id}/confirm", headers=headers)
    assert confirm.status_code == 200
    body = confirm.json()
    assert body["created_count"] == 2
    assert body["skipped_count"] == 0

    listing = client.get("/api/v1/hr/employees", headers=headers)
    assert listing.json()["total"] == 2


def test_confirm_import_twice_conflicts(client, mock_clerk_user):
    headers = register_hr(client, mock_clerk_user, "clerk_imp_4", "Quartz Inc", "hr@quartz.com")
