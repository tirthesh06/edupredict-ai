# EduPredict AI — Production Deployment Guide

This guide covers deploying **EduPredict AI** to **PostgreSQL Hosting**, **Render (Backend)**, and **Vercel (Frontend)** without modifying any source code.

---

## 1. Hosted PostgreSQL Setup (Neon / Supabase / Render PostgreSQL)
1. Create a PostgreSQL 15+ database in your preferred provider (e.g., Neon, Supabase, or Render PostgreSQL).
2. Copy the connection string (`DATABASE_URL`), e.g.:
   `postgresql://user:password@host:5432/edupredict_db?sslmode=require`

---

## 2. Backend Deployment on Render
1. Push the `edupredict-ai` repository to GitHub.
2. In Render, click **New -> Blueprint** (uses `render.yaml`) or **New -> Web Service**:
   - **Root Directory:** `backend`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Health Check Path:** `/api/health`
3. Set these **Environment Variables** in Render:
   - `DATABASE_URL`: Your hosted PostgreSQL connection string
   - `JWT_SECRET_KEY`: A strong random 256-bit secret string
   - `CORS_ORIGINS`: `https://your-vercel-app.vercel.app`
   - `APP_ENV`: `production`
4. Verify the backend is live by running:
   ```powershell
   python scripts/smoke_test.py https://your-backend.onrender.com
   ```

---

## 3. Frontend Deployment on Vercel
1. In Vercel, import your GitHub repository:
   - **Root Directory:** `frontend`
   - **Framework Preset:** `Vite`
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
   - `frontend/vercel.json` is already configured so all 36 React Router routes work on direct browser refresh.
2. Set this **Environment Variable** in Vercel:
   - `VITE_API_BASE_URL`: `https://your-backend.onrender.com/api`
3. Click **Deploy**.

---

## 4. Apache Spark in Production
Render/Vercel web dynos do not host a multi-node Apache Spark cluster by default.
- The web app remains 100% operational without Spark (`spark/jobs/run_spark_pipeline.py` honestly reports `NOT_RUN` if PySpark is absent).
- To run distributed Spark jobs in production, provision a Spark cluster (e.g., AWS EMR, Databricks, or a dedicated VM with JDK 17 + PySpark 3.5+) and execute `python spark/jobs/run_spark_pipeline.py`.
