import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def _get_student_token():
    res = client.post("/api/auth/login", json={"email": "student@edupredict.ai", "password": "Student@123"})
    if res.status_code == 200:
        return res.json()["access_token"]
    # fallback: register temp student
    email = "phase16_qa_student@example.com"
    client.post("/api/auth/register", json={
        "full_name": "Phase16 QA",
        "email": email,
        "password": "Password@123",
        "confirm_password": "Password@123",
        "terms_accepted": True,
        "role": "student",
    })
    r2 = client.post("/api/auth/login", json={"email": email, "password": "Password@123"})
    assert r2.status_code == 200
    return r2.json()["access_token"]


def test_default_colleges_exclude_synthetic():
    res = client.get("/api/colleges?limit=50")
    assert res.status_code == 200
    data = res.json()
    assert data["total"] >= 3600
    for item in data["items"]:
        assert item["verification_status"] != "SYNTHETIC_DEMO"


def test_predictor_three_modes():
    token = _get_student_token()
    headers = {"Authorization": f"Bearer {token}"}

    # Mode A: Marks
    r_marks = client.post("/api/predictions/admission", headers=headers, json={
        "entrance_exam": "MHT CET",
        "input_mode": "marks",
        "marks": 145,
        "category": "OPEN",
        "preferred_branch": "Computer",
    })
    assert r_marks.status_code == 200
    assert r_marks.json()["input_mode"] == "marks"
    assert len(r_marks.json()["historical_official_matches"]) > 0

    # Mode B: Rank
    r_rank = client.post("/api/predictions/admission", headers=headers, json={
        "entrance_exam": "MHT CET",
        "input_mode": "rank",
        "rank": 5000,
        "category": "OPEN",
        "preferred_branch": "Computer",
    })
    assert r_rank.status_code == 200
    assert r_rank.json()["input_mode"] == "rank"

    # Mode C: Percentile
    r_pct = client.post("/api/predictions/admission", headers=headers, json={
        "entrance_exam": "MHT CET",
        "input_mode": "percentile",
        "percentile": 97.5,
        "category": "OPEN",
        "preferred_branch": "Computer",
    })
    assert r_pct.status_code == 200
    assert r_pct.json()["input_mode"] == "percentile"
