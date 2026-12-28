import os
import sys

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BACKEND_DIR = os.path.join(BASE_DIR, "backend")
PY_PKG_DIR = os.path.join(BASE_DIR, "py_packages")
for p in (BACKEND_DIR, PY_PKG_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

from fastapi.testclient import TestClient
from app.main import app


def test_end_to_end():
    with TestClient(app) as client:
        # 1. Health check
        r = client.get("/api/health")
        assert r.status_code == 200 and r.json()["status"] == "healthy"

        # 2. Verify public registration CANNOT create admin (403), while consultant & student succeed
        import uuid
        tag = uuid.uuid4().hex[:6]
        blocked_admin = client.post("/api/auth/register", json={"full_name": "Evil Admin", "email": f"evil_{tag}@test.edupredict.ai", "password": "Password123", "role": "admin"})
        assert blocked_admin.status_code == 403, f"Admin self-registration should be 403, got {blocked_admin.status_code}"

        # Provision an authorized admin via DB/auth helper for RBAC testing
        from app.database.config import SessionLocal
        from app.models.models import User
        from app.auth.security import hash_password
        db = SessionLocal()
        admin_email = f"admin_{tag}@test.edupredict.ai"
        db.add(User(full_name="Test Admin", email=admin_email, password_hash=hash_password("Pass_admin_123"), role="admin"))
        db.commit()
        db.close()

        tokens = {}
        lr_admin = client.post("/api/auth/login", json={"email": admin_email, "password": "Pass_admin_123"})
        assert lr_admin.status_code == 200
        tokens["admin"] = lr_admin.json()["access_token"]

        for role in ["consultant", "student"]:
            email = f"{role}_{tag}@test.edupredict.ai"
            pw = f"Pass_{role}_123"
            rr = client.post("/api/auth/register", json={"full_name": f"Test {role}", "email": email, "password": pw, "role": role})
            assert rr.status_code == 201, f"Register failed for {role}: {rr.text}"
            lr = client.post("/api/auth/login", json={"email": email, "password": pw})
            assert lr.status_code == 200, f"Login failed for {role}: {lr.text}"
            tokens[role] = lr.json()["access_token"]

        admin_hdr = {"Authorization": f"Bearer {tokens['admin']}"}
        cons_hdr = {"Authorization": f"Bearer {tokens['consultant']}"}
        stud_hdr = {"Authorization": f"Bearer {tokens['student']}"}

        # 3. RBAC check: student cannot list all students
        assert client.get("/api/students", headers=stud_hdr).status_code == 403

        # 4. Student CRUD by consultant
        new_stu = {
            "full_name": "QA Test Student",
            "email": "qa.student@edupredict.demo",
            "entrance_exam": "MHT CET",
            "entrance_score": 97.2,
            "entrance_rank": 3800,
            "category": "OPEN",
            "gender": "Female",
            "home_state": "Maharashtra",
            "preferred_branch": "Computer Engineering",
            "annual_budget": 250000,
        }
        cr = client.post("/api/students", json=new_stu, headers=cons_hdr)
        assert cr.status_code == 201
        sid = cr.json()["id"]
        assert client.get(f"/api/students/{sid}", headers=cons_hdr).status_code == 200
        assert client.put(f"/api/students/{sid}", json={"entrance_rank": 3600}, headers=cons_hdr).status_code == 200
        assert client.delete(f"/api/students/{sid}", headers=cons_hdr).status_code == 200

        # 5. Colleges & Compare
        col_res = client.get("/api/colleges?exam=MHT%20CET")
        assert col_res.status_code == 200 and col_res.json()["total"] > 0
        cmp_res = client.get("/api/colleges/compare?ids=1,2,4")
        assert cmp_res.status_code == 200 and len(cmp_res.json()) == 3

        # 6. ML Admission Prediction
        pred_res = client.post(
            "/api/predictions/admission",
            json={
                "entrance_exam": "MHT CET",
                "score": 98.45,
                "rank": 2150,
                "category": "OPEN",
                "gender": "Male",
                "home_state": "Maharashtra",
                "preferred_branch": "Computer Engineering",
                "preferred_location": "Pune",
                "budget": 200000,
            },
            headers=cons_hdr,
        )
        assert pred_res.status_code == 200
        pdata = pred_res.json()
        assert "estimated_admission_probability" in pdata
        assert "logistic_regression" in pdata["model_version"]

        # 7. Recommendations
        rec_res = client.post(
            "/api/recommendations/colleges",
            json={
                "entrance_exam": "JEE Main",
                "score": 97.8,
                "rank": 24000,
                "category": "OPEN",
                "gender": "Male",
                "home_state": "Maharashtra",
                "preferred_branch": "Computer Science",
                "budget": 250000,
            },
            headers=stud_hdr,
        )
        assert rec_res.status_code == 200
        rdata = rec_res.json()
        assert rdata["total_evaluated"] > 0

        # 8. Analytics & Cutoffs & ML Metrics & Spark
        assert client.get("/api/analytics/overview").status_code == 200
        assert client.get("/api/analytics/cutoffs?exam=MHT%20CET&category=OPEN").status_code == 200
        assert client.get("/api/ml/models/metrics").status_code == 200
        assert client.get("/api/spark/jobs").status_code == 200

        # 9. Reports (PDF & CSV)
        pdf_res = client.post("/api/reports/generate", json={"report_type": "Student Admission Report", "format": "PDF"}, headers=admin_hdr)
        assert pdf_res.status_code == 200 and pdf_res.headers["content-type"] == "application/pdf"
        csv_res = client.post("/api/reports/generate", json={"report_type": "College Comparison Report", "format": "CSV"}, headers=admin_hdr)
        assert csv_res.status_code == 200 and "text/csv" in csv_res.headers["content-type"]
