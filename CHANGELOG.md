# Changelog — EduPredict AI

## v1.0.0 (2026-12-28)
- **Phases 10–14:** Imported `41` Gadchiroli colleges (`36/36` Maharashtra districts), `533` NIRF 2024 institutions (`32/36` States/UTs, `3,650` official colleges), `26,820` `VERIFIED_OFFICIAL` MHT-CET cutoffs, cataloged official scholarships, and verified synthetic cleanup backup/dry-run.
- **Phase 15:** Installed Eclipse Temurin OpenJDK 17 and PySpark 3.5.4 on `D:\tools\` and executed real Spark SQL/DataFrame analytics across `42,442` records (`SPARK_EXIT=0`).
- **Phases 16–18 & Theme QA:** Implemented Predictor Modes A/B/C, excluded `SYNTHETIC_DEMO` from default college search, fixed all Light/Dark Mode contrast, Recharts, and `390x844` mobile header issues across Public, Student, Consultant, and Admin portals.
- **Phases 19–32:** Hardened `backend/app/database/config.py` (`postgres://` normalization + pooling), `backend/app/main.py` (logging + safe 500 handler), `render.yaml`, added `test_phase27_security_and_api.py` (`10 passed`), and synchronized with `tirthesh06/edupredict-ai`.
