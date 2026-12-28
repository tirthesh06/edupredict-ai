# Final Real Data Verification Report

| Metric / Deliverable | Result / Value |
| :--- | :--- |
| **Official Sources Inspected** | 11 portals + 11 NIRF endpoints |
| **Successful Official PDF Downloads** | 2 (`dohe_institutions_of_national_importance.pdf`, `ugc_autonomous_colleges.pdf`) |
| **Unique Official Institutions Imported** | `1,945` (`OFFICIAL_BUT_PARTIAL`) across 26+ Indian states/UTs |
| **Duplicates Removed** | `50` during validation + `0` on idempotent re-import |
| **Rejected Records** | `0` |
| **Records Requiring Review** | See `documentation/INSTITUTION_MATCHING_REPORT.csv` |
| **Database Total Colleges** | `1,992` (`1,945` official + `47` `SYNTHETIC_DEMO`) |
| **Frontend Build & API E2E** | `vite build` + `pytest tests/test_e2e_api.py` |
| **Spark Status** | `NOT_RUN` (JDK 17 & PySpark not installed locally) |
| **ML Training Status** | Trained on `SYNTHETIC_DEMO` (`logistic_regression-v1.0`, ROC-AUC `0.8489`); real-data cutoff ML remains `BLOCKED` until official cutoff CSVs are manually supplied |
