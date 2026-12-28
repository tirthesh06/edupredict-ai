"""
Pre-Deployment Validation Script for EduPredict AI.
Verifies:
1. Sample datasets exist.
2. Trained ML artifacts & manifest exist.
3. Frontend production build (dist/index.html) exists.
4. End-to-end backend/ML pytest suite passes.
"""

import os
import sys
import subprocess

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

REQUIRED_FILES = [
    "data/sample/sample_colleges.csv",
    "data/sample/sample_cutoffs.csv",
    "data/sample/sample_students.csv",
    "data/sample/sample_admissions.csv",
    "ml/saved_models/manifest.json",
    "ml/saved_models/logistic_regression/model.joblib",
    "ml/saved_models/decision_tree/model.joblib",
    "ml/saved_models/random_forest/model.joblib",
    "ml/saved_models/gradient_boosting/model.joblib",
    "ml/reports/evaluation_report.json",
    "frontend/dist/index.html",
    "frontend/vercel.json",
    "render.yaml",
    "backend/alembic.ini",
]


def main():
    print("=== EduPredict AI Pre-Deployment Validation ===")
    missing = [f for f in REQUIRED_FILES if not os.path.exists(os.path.join(BASE_DIR, f))]
    if missing:
        print("FAIL: Missing required files:")
        for m in missing:
            print(f"  - {m}")
        sys.exit(1)
    print(f"PASS: All {len(REQUIRED_FILES)} required artifacts and build files present.")

    res = subprocess.run([sys.executable, "-m", "pytest", os.path.join(BASE_DIR, "tests", "test_e2e_api.py"), "-v"], cwd=BASE_DIR)
    if res.returncode != 0:
        print("FAIL: Backend E2E test suite failed.")
        sys.exit(res.returncode)
    print("PASS: Pre-deployment validation succeeded.")


if __name__ == "__main__":
    main()
