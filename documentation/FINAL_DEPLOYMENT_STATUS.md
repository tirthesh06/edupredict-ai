# EduPredict AI — Final Deployment Status

- **Deployment Status:** `NOT_DEPLOYED` (running locally on `http://localhost:5173`; live cloud deployment requires external hosting credentials).
- **Prepared Config Files:** `vercel.json`, `render.yaml`, `Dockerfile`, `requirements.txt`, `frontend/package.json`, `.env.example`, `backend/alembic.ini`, `scripts/pre_deploy_check.py`.
- **Exact Deployment Steps:**
  1. Free disk space on `C:` locally and run `npm run build` (`frontend/`) + `python scripts/pre_deploy_check.py`.
  2. Provision hosted PostgreSQL and set `DATABASE_URL`, `JWT_SECRET_KEY`, `CORS_ORIGINS`, and `ENVIRONMENT=production` on Render; run `alembic upgrade head` and start `uvicorn app.main:app`.
  3. Set `VITE_API_BASE_URL` on Vercel and deploy `frontend/`.
  4. Optionally approve Phase 14 deletion of `47` `SYNTHETIC_DEMO` colleges and `11,925` synthetic cutoffs before migrating data to production PostgreSQL.
