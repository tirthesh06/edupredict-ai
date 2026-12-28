# Real Data Migration Report

- **Database Backup Created:** `backups/edupredict_pre_real_data_backup.db`
- **Synthetic Archive Created:** `data/archive_synthetic/` (`sample_colleges.csv`, `sample_cutoffs.csv`, `sample_students.csv`, `sample_admissions.csv`)
- **Schema Extensions Applied:** Added `verification_status`, `source_url`, and `affiliating_university` to `colleges` table (`backend/app/models/models.py`).
- **Dry-Run & Idempotent UPSERT (`scripts/data_pipeline/validate_and_import.py`):**
  - **Run 1:** `inserted=1945`, `updated=0`, `total_colleges_in_db=1992`
  - **Run 2 (Idempotency Check):** `inserted=0`, `updated=1945`, `total_colleges_in_db=1992` (0 duplicates created)
- **Provenance Separation:** Official records carry `data_source = OFFICIAL_DOHE_INI_2025` or `OFFICIAL_UGC_2026` and `verification_status = OFFICIAL_BUT_PARTIAL`. Demo records remain tagged `SYNTHETIC_DEMO`.
