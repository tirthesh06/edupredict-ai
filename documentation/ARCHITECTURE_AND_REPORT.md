# EduPredict AI — Architecture, ML Methodology & Testing Report

## 1. System Architecture
- **Frontend:** React 18 + Vite + Tailwind CSS + React Router (36 routes) + Recharts + Lucide Icons + Axios.
- **Backend:** FastAPI + Pydantic + SQLAlchemy ORM (20 relational tables) + PyJWT + Bcrypt RBAC + ReportLab PDF/CSV export.
- **ML Engine:** Chronological split (`2021–2024` train: 4,804 rows, `2025` test: 1,196 rows) across 6 models:
  - Logistic Regression (Acc: `0.7702`, Prec: `0.7799`, Rec: `0.7774`, F1: `0.7786`, ROC-AUC: `0.8489`)
  - Decision Tree (Acc: `0.7425`, Prec: `0.7439`, Rec: `0.7696`, F1: `0.7565`, ROC-AUC: `0.8273`)
  - Random Forest (Acc: `0.7726`, Prec: `0.7691`, Rec: `0.8041`, F1: `0.7862`, ROC-AUC: `0.8391`)
  - Gradient Boosting (Acc: `0.7759`, Prec: `0.7746`, Rec: `0.8025`, F1: `0.7883`, ROC-AUC: `0.8459`)
  - K-Means Clustering (4 student profile clusters)
  - Collaborative Filtering (SVD latent factor matrix over 47 colleges)
- **Big Data / Graph:** PySpark SQL/MLlib/Streaming runner (`spark/jobs/run_spark_pipeline.py`) + NetworkX graph analytics (`57 nodes, 146 edges`).

## 2. Known Limitations & Environment Notes
1. Local PostgreSQL server and PySpark/JDK 17 are not installed on this Windows machine; SQLite (`edupredict.db`) is active for local persistence and Spark status is honestly reported as `NOT_RUN` until PySpark + JDK 17 are installed.
2. Windows Application Control (`WinError 4551`) blocked unsigned `.pyd`/`.dll` files in `sklearn` and `torch`; therefore, all 6 ML algorithms are implemented cleanly in pure NumPy + SciPy (`ml/training/ml_algorithms.py`) with full `.joblib` serialization.
3. Live cloud deployment (Vercel/Render) is prepared via `.env.example`, `docker-compose.yml`, and `npm run build` (`dist/`), and awaits user credentials/accounts to deploy.
