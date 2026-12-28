# EduPredict AI — API Documentation

**Base URL (Local):** `http://localhost:8000`  
**Interactive OpenAPI Docs:** `/docs` and `/redoc`

## Health & System
- `GET /api/health` — Returns service health and database connectivity (`{"status": "healthy", "database_connected": true}`).

## Authentication & RBAC (`/api/auth`)
- `POST /api/auth/register` — Public registration for `student` and `consultant` roles (rejects `admin` with HTTP 403).
- `POST /api/auth/login` — Issues JWT bearer token (`HS256`).
- `GET /api/auth/me` — Returns current authenticated user profile.
- `GET /api/auth/users` — Admin-only user list.
- `PUT /api/auth/users/{user_id}/role` — Admin-only role assignment.

## Colleges & Cutoffs (`/api/colleges`, `/api/analytics`)
- `GET /api/colleges` — Paginated college search (`search`, `exam`, `state`, `source_filter`, `max_fees`, `hostel`, `sort_by`). Excludes `SYNTHETIC_DEMO` by default.
- `GET /api/colleges/compare?ids=1,2` — Side-by-side comparison (up to 4 institutions).
- `GET /api/colleges/saved/list`, `POST /api/colleges/saved` — User saved colleges.
- `GET /api/analytics/cutoffs` — Historical cutoff trends, round comparison, and verified official records.
- `GET /api/analytics/overview` — Platform KPIs and state distribution.

## Admission Predictor (`/api/predictions`)
- `POST /api/predictions/admission` — Supports `input_mode`: `"marks"`, `"rank"`, or `"percentile"`. Returns `historical_official_matches` strictly from `VERIFIED_OFFICIAL` cutoffs without fabricating marks-to-rank conversions.
- `GET /api/predictions/history` — Saved prediction history (scoped to student for student role).

## ML, Spark & Reports
- `GET /api/ml/models`, `POST /api/ml/retrain` — Model metadata and training history.
- `GET /api/spark/status`, `POST /api/spark/run` — Spark execution telemetry (`spark/jobs/spark_execution_report.json`).
- `GET /api/reports/history`, `POST /api/reports/generate`, `GET /api/reports/{id}/download` — PDF & CSV report generation.
