# EduPredict AI — Production Readiness Checklist

- [x] All 36 frontend routes implemented & verified in live browser (`0` console errors, `0` HTTP ≥ 400 errors)
- [x] All 3 user roles (`admin`, `consultant`, `student`) with JWT + Bcrypt RBAC & no hardcoded demo accounts on `/login`
- [x] 20 SQLAlchemy models + Alembic initial migration (`adf964242a6a`)
- [x] ML training pipeline (`ml/training/train_models.py`) + `.joblib` artifacts + chronological 2025 holdout evaluation
- [x] Dream / Target / Safe recommendation engine with eligibility, budget, hostel, and disclaimer enforcement
- [x] PDF & CSV report generation (`reportlab` + `csv`)
- [x] Security headers, auth rate limiting, `.gitignore`, `.env.example`
- [x] `frontend/vercel.json`, `render.yaml`, `backend/Dockerfile`, `DEPLOYMENT.md`, `POSTGRESQL_SETUP.md`, `SPARK_SETUP.md`
- [x] Pre-deployment validation (`scripts/pre_deploy_check.py`) & post-deployment smoke test (`scripts/smoke_test.py`)
- [ ] Hosted PostgreSQL provisioned & `alembic upgrade head` executed against PostgreSQL
- [ ] Render backend & Vercel frontend deployed with user credentials
- [ ] PySpark + Java 17 executed in a Spark-enabled environment
