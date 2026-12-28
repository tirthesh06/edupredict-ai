import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_and_security_headers():
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert data["database_connected"] is True
    assert res.headers.get("x-content-type-options") == "nosniff"
    assert res.headers.get("x-frame-options") == "DENY"
    assert res.headers.get("referrer-policy") == "strict-origin-when-cross-origin"


def test_sqli_protection_on_college_search():
    res = client.get("/api/colleges?search=' OR '1'='1")
    assert res.status_code == 200
    assert "items" in res.json()


def test_unauthenticated_and_rbac_protection():
    # Unauthenticated protected endpoints must reject
    assert client.get("/api/auth/me").status_code in (401, 403)
    assert client.get("/api/auth/users").status_code in (401, 403)
    assert client.post("/api/predictions/admission", json={"entrance_exam": "MHT CET"}).status_code in (401, 403)

    # Register/login a temporary student and verify they cannot access admin endpoints
    email = "phase27_sec_student@example.com"
    client.post("/api/auth/register", json={
        "full_name": "Phase27 Student",
        "email": email,
        "password": "Password@123",
        "confirm_password": "Password@123",
        "terms_accepted": True,
        "role": "student",
    })
    login_res = client.post("/api/auth/login", json={"email": email, "password": "Password@123"})
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Student allowed on /api/auth/me and /api/colleges
    assert client.get("/api/auth/me", headers=headers).status_code == 200
    assert client.get("/api/colleges?limit=5", headers=headers).status_code == 200

    # Student forbidden on admin endpoints
    assert client.get("/api/auth/users", headers=headers).status_code == 403
    assert client.put("/api/auth/users/1/role", headers=headers, json={"role": "admin"}).status_code == 403
