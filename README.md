# EduPredict AI
**A Distributed Admission Consulting Analytics Platform for Indian Students Using Apache Spark & Machine Learning**

## Overview
EduPredict AI is a full-stack academic research platform supporting **MHT CET**, **JEE Main**, **JEE Advanced**, **NEET**, and **CUET** across three role-based portals (**Administrator**, **Admission Consultant**, and **Student**), with **36 implemented routes**, **FastAPI + SQLAlchemy/PostgreSQL** backend, **trained ML models**, **Dream/Target/Safe college recommendations**, **Recharts analytics**, **Apache Spark jobs**, and **PDF/CSV report exports**.

## Authentication & User Roles
Register directly at `/register` or sign in at `/login` with any email and password across all three portals:
- **Administrator** (`/admin/overview`)
- **Admission Consultant** (`/consultant/dashboard`)
- **Student** (`/student/dashboard`)

## Quick Start (Local Demo)
### 1. Start Backend (FastAPI on port 8000)
```powershell
cd "d:\EDUPREDICT AI\edupredict-ai\backend"
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### 2. Start Frontend (Vite React on port 5173)
```powershell
cd "d:\EDUPREDICT AI\edupredict-ai\frontend"
npm run dev
```
Open `http://localhost:5173` in your browser.

### 3. Train ML Models & Run Spark Pipeline
```powershell
python "d:\EDUPREDICT AI\edupredict-ai\ml\training\train_models.py"
python "d:\EDUPREDICT AI\edupredict-ai\spark\jobs\run_spark_pipeline.py"
```

## Architecture & Honest Limitations
- **Data Provenance:** All bundled datasets (`sample_colleges.csv`, `sample_cutoffs.csv`, `sample_students.csv`, `sample_admissions.csv`) are clearly labelled `SYNTHETIC_DEMO` and do not represent official JoSAA/MHT-CET/MCC/NTA statistics.
- **Database:** Configured for PostgreSQL via `DATABASE_URL` in `.env`, with automatic SQLite (`edupredict.db`) fallback when local PostgreSQL is not running.
- **Apache Spark:** `spark/jobs/run_spark_pipeline.py` executes real PySpark SQL, MLlib, and Structured Streaming when PySpark + JDK 17 are installed, and honestly reports `NOT_RUN` when PySpark is absent, alongside NetworkX graph analytics (noting GraphX is Scala/Java-only).
- **Predictions:** Statistical estimates from trained models (`ml/saved_models/`) — never guaranteed admissions.
