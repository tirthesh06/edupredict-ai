import os
import sys
import uuid

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BACKEND_DIR = os.path.join(BASE_DIR, "backend")
PY_PKG_DIR = os.path.join(BASE_DIR, "py_packages")
for p in (BACKEND_DIR, PY_PKG_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

from fastapi.testclient import TestClient
from app.main import app
from app.database.config import SessionLocal
from app.models.models import User
from app.auth.security import hash_password


def test_phase6_auth_and_rbac():
    tag = uuid.uuid4().hex[:6]
    with TestClient(app) as client:
        # 1. Unauthenticated access to protected routes -> 401
        assert client.get("/api/auth/me").status_code == 401
        assert client.get("/api/students").status_code == 401
        assert client.get("/api/auth/users").status_code == 401
        assert client.post("/api/ml/train").status_code == 401

        # 2. Invalid/expired JWT token -> 401
        assert client.get("/api/auth/me", headers={"Authorization": "Bearer invalid.jwt.token"}).status_code == 401

        # 3. Admin self-registration rejected -> 403
        r_adm = client.post("/api/auth/register", json={"full_name": "Bad", "email": f"bad_{tag}@test.ai", "password": "Password123", "role": "admin"})
        assert r_adm.status_code == 403

        # 4. Student registration & duplicate email -> 201 then 400
        s_email = f"stu_{tag}@test.ai"
        r_stu = client.post("/api/auth/register", json={"full_name": "Stu", "email": s_email, "password": "Password123", "role": "student"})
        assert r_stu.status_code == 201
        s_tok = r_stu.json()["access_token"]
        assert client.post("/api/auth/register", json={"full_name": "Stu", "email": s_email, "password": "Password123", "role": "student"}).status_code == 400

        # 5. Consultant registration -> 201
        c_email = f"con_{tag}@test.ai"
        r_con = client.post("/api/auth/register", json={"full_name": "Con", "email": c_email, "password": "Password123", "role": "consultant"})
        assert r_con.status_code == 201
        c_tok = r_con.json()["access_token"]

        # 6. Invalid password login -> 401
        assert client.post("/api/auth/login", json={"email": s_email, "password": "WrongPassword"}).status_code == 401

        # 7. Student attempting consultant/admin APIs -> 403
        s_hdr = {"Authorization": f"Bearer {s_tok}"}
        assert client.get("/api/students", headers=s_hdr).status_code == 403
        assert client.get("/api/auth/users", headers=s_hdr).status_code == 403
        assert client.post("/api/ml/train", headers=s_hdr).status_code == 403

        # 8. Consultant attempting admin-only APIs -> 403
        c_hdr = {"Authorization": f"Bearer {c_tok}"}
        assert client.get("/api/students", headers=c_hdr).status_code == 200
        assert client.get("/api/auth/users", headers=c_hdr).status_code == 403
        assert client.post("/api/ml/train", headers=c_hdr).status_code == 403

        # 9. Authorized Admin login & role assignment
        db = SessionLocal()
        a_email = f"adm_{tag}@test.ai"
        db.add(User(full_name="Adm", email=a_email, password_hash=hash_password("AdminPass123"), role="admin"))
        db.commit()
        stu_id = db.query(User).filter(User.email == s_email).first().id
        db.close()

        a_tok = client.post("/api/auth/login", json={"email": a_email, "password": "AdminPass123"}).json()["access_token"]
        a_hdr = {"Authorization": f"Bearer {a_tok}"}
        assert client.get("/api/auth/users", headers=a_hdr).status_code == 200
        r_role = client.put(f"/api/auth/users/{stu_id}/role", json={"role": "consultant"}, headers=a_hdr)
        assert r_role.status_code == 200 and r_role.json()["role"] == "consultant"
