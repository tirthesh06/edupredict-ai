# EduPredict AI — Testing Guide

## 1. Backend & Integration Suite (`pytest`)
Run from repository root (`pytest.ini` configures `testpaths = tests`):
```powershell
pytest -v
```
**Latest Verified Run:** `10 passed, 2 warnings in 8.12s` (`PYTEST_EXIT=0`).
- `tests/test_e2e_api.py`
- `tests/test_phase6_auth_rbac.py`
- `tests/test_phase9_bulk_importer.py`
- `tests/test_phase16_predictor_and_safety.py`
- `tests/test_phase27_security_and_api.py`

## 2. Pre-Deployment Smoke Check
```powershell
python scripts/pre_deploy_check.py
```
**Latest Verified Run:** `PREDEPLOY_EXIT=0` (`PASS: All 14 required artifacts and build files present.`).

## 3. Frontend Production Build
```powershell
cd frontend
npm run build
```
**Latest Verified Run:** `BUILD_EXIT=0` (`2090 modules transformed`, `✓ built in 8.13s`).

## 4. Apache Spark 3.5.4 Execution
```powershell
$env:JAVA_HOME = "D:\tools\java17\jdk-17.0.21.1+2"
$env:PATH = "$env:JAVA_HOME\bin;$env:PATH"
python spark/jobs/run_spark_real_pipeline.py
```
**Latest Verified Run:** `SPARK_EXIT=0` (`42,442` records processed).
