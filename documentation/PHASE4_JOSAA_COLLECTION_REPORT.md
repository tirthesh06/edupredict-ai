# Phase 4 — JoSAA Collection Report

- **Official Portals Inspected:** `josaa.nic.in`, `josaa.admissions.nic.in`, `csab.nic.in` (`5` core endpoints + archive pages).
- **Reference Documents Downloaded:**
  1. `data/external/josaa/raw/josaa_business_rules_2025.pdf`
  2. `data/external/josaa/raw/josaa_special_eligibility_2025.pdf`
- **Official OR-CR (Opening/Closing Rank) Records Parsed/Imported:** `0` (`VERIFIED_OFFICIAL_JOSAA = 0`).
  - **Reason:** JoSAA does not publish static CSV/Excel/PDF OR-CR dumps; `openingclosingrankarchieve.aspx` and `currentorcr.aspx` require interactive ASP.NET WebForms (`__VIEWSTATE`) session postbacks.
- **Database Integrity Preserved:** Existing `2,353` colleges and `33,343` cutoffs (`21,418` `VERIFIED_OFFICIAL` MHT-CET + `11,925` `SYNTHETIC_DEMO`) were not modified or overwritten.
- **Ready-to-Run Ingestion Pipeline:** [phase4_josaa_pipeline.py](file:///d:/EDUPREDICT%20AI/edupredict-ai/scripts/data_pipeline/phase4_josaa_pipeline.py) validates `Opening Rank <= Closing Rank`, IIT/NIT/IIIT/GFTI classification, gender pool, quota, and seat type as soon as manually exported CSV/XLSX files are placed in `data/external/josaa/raw/`.
