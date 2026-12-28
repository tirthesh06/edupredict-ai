# EduPredict AI — Backend Test Report

- **Project Root:** `d:\EDUPREDICT AI\edupredict-ai`
- **Environment:** `Python 3.13.3`, `TEMP=D:\EDUPREDICT_TEMP`, `TMP=D:\EDUPREDICT_TEMP`, `PIP_CACHE_DIR=D:\EDUPREDICT_TEMP\pip-cache`

## 1. Pytest Suite (`pytest -v`)
- **Exit Code:** `0` (`PYTEST_EXIT=0`)
- **Result:** **`7 passed, 2 warnings in 11.55s`**
  - `tests/test_e2e_api.py::test_end_to_end` — PASSED
  - `tests/test_phase16_predictor_and_safety.py::test_default_colleges_exclude_synthetic` — PASSED
  - `tests/test_phase16_predictor_and_safety.py::test_predictor_three_modes` — PASSED
  - `tests/test_phase6_auth_rbac.py::test_phase6_auth_and_rbac` — PASSED
  - `tests/test_phase9_bulk_importer.py::test_csv_and_josaa_template` — PASSED
  - `tests/test_phase9_bulk_importer.py::test_json_and_duplicate_rejection` — PASSED
  - `tests/test_phase9_bulk_importer.py::test_pdf_extraction` — PASSED

## 2. Pre-Deployment Validation (`python scripts/pre_deploy_check.py`)
- **Exit Code:** `0` (`PREDEPLOY_EXIT=0`)
- **Result:** `1 passed, 2 warnings in 5.00s` (`PASS: All 14 required artifacts and build files present.`, `PASS: Pre-deployment validation succeeded.`)
