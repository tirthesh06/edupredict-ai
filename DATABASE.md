# EduPredict AI — Database Documentation

## Engine & Configuration
- **Local Development:** SQLite (`edupredict.db`)
- **Production:** PostgreSQL via `DATABASE_URL` (`postgres://` automatically normalized to `postgresql://`, `pool_pre_ping=True`, `pool_size=10`, `max_overflow=20`).
- **Migrations:** Alembic (`backend/alembic.ini`, `backend/alembic/versions/`).

## Verified Current Counts (`edupredict.db`)
- **Colleges (`colleges`):** `3,697` total (`3,650` `OFFICIAL_BUT_PARTIAL` across `36/36` Maharashtra districts and `32/36` Indian States/UTs + `533` NIRF 2024 ranks; `47` `SYNTHETIC_DEMO` isolated from default search).
- **Admission Cutoffs (`admission_cutoffs`):** `38,745` total (`26,820` `VERIFIED_OFFICIAL` MHT-CET Engineering/Pharmacy/MBA-MMS + `11,925` `SYNTHETIC_DEMO`).
- **Backup & Restore:** Pre-cleanup backup verified at `backups/edupredict_pre_phase14_backup.db` (`PRAGMA integrity_check: ok`).
