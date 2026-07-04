from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_super_admin_bootstrap_login_and_password_reset_flow():
    bootstrap = client.post(
        "/auth/super-admin/bootstrap",
        json={"email": "super@example.com", "password": "StrongPass123!"},
    )
    assert bootstrap.status_code == 201

    login = client.post(
        "/auth/login",
        json={"email": "super@example.com", "password": "StrongPass123!"},
    )
    assert login.status_code == 200
    payload = login.json()
    assert payload["access_token"]
    assert payload["refresh_token"]

    forgot = client.post(
        "/auth/forgot-password",
        json={"email": "super@example.com"},
    )
    assert forgot.status_code == 200

    reset_token = forgot.json()["reset_token"]
    reset = client.post(
        "/auth/reset-password",
        json={"token": reset_token, "new_password": "NewStrongPass123!"},
    )
    assert reset.status_code == 200


def test_admin_can_create_company_and_salesperson_and_assign_shift():
    company = client.post(
        "/companies",
        json={"name": "Acme Corp"},
        headers={"Authorization": "Bearer " + client.post(
            "/auth/login",
            json={"email": "super@example.com", "password": "NewStrongPass123!"},
        ).json()["access_token"]},
    )
    assert company.status_code == 201

    admin = client.post(
        "/admins",
        json={"email": "admin@example.com", "password": "AdminPass123!", "full_name": "Admin One"},
        headers={"Authorization": "Bearer " + client.post(
            "/auth/login",
            json={"email": "super@example.com", "password": "NewStrongPass123!"},
        ).json()["access_token"]},
    )
    assert admin.status_code == 201

    salesperson = client.post(
        "/salespersons",
        json={"email": "sales@example.com", "password": "SalesPass123!", "full_name": "Sales One"},
        headers={"Authorization": "Bearer " + client.post(
            "/auth/login",
            json={"email": "admin@example.com", "password": "AdminPass123!"},
        ).json()["access_token"]},
    )
    assert salesperson.status_code == 201

    shift = client.post(
        "/shifts",
        json={"salesperson_id": salesperson.json()["id"], "start_time": "09:00", "end_time": "18:00"},
        headers={"Authorization": "Bearer " + client.post(
            "/auth/login",
            json={"email": "admin@example.com", "password": "AdminPass123!"},
        ).json()["access_token"]},
    )
    assert shift.status_code == 201
