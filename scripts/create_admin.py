"""
Secure CLI Script to Provision an Administrator Account.
Usage: python scripts/create_admin.py --name "Admin Name" --email "admin@example.com" --password "StrongPassword"
"""

import os
import sys
import argparse

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BACKEND_DIR = os.path.join(BASE_DIR, "backend")
PY_PKG_DIR = os.path.join(BASE_DIR, "py_packages")
for p in (BACKEND_DIR, PY_PKG_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

from app.database.config import SessionLocal
from app.models.models import User, AuditLog
from app.auth.security import hash_password


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", required=True)
    parser.add_argument("--email", required=True)
    parser.add_argument("--password", required=True)
    args = parser.parse_args()

    db = SessionLocal()
    try:
        if db.query(User).filter(User.email == args.email).first():
            print(f"User {args.email} already exists.")
            return
        admin = User(
            full_name=args.name,
            email=args.email,
            password_hash=hash_password(args.password),
            role="admin",
        )
        db.add(admin)
        db.flush()
        db.add(AuditLog(user_id=admin.id, action="CLI_ADMIN_PROVISION", resource="users", details=args.email))
        db.commit()
        print(f"Provisioned admin user: {args.email}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
