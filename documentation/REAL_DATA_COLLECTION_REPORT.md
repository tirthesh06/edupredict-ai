# Real Data Collection Report

- **Official Sources Inspected:** 11 portals + 11 NIRF year/category endpoints + 2 official PDF directories
- **Successful Official File Downloads:**
  1. `data/external/raw/dohe_institutions_of_national_importance.pdf` (37 pages, Ministry of Education / DoHE)
  2. `data/external/raw/ugc_autonomous_colleges.pdf` (80 pages, `905,731` bytes, `sha256: 875cbbae2ccf11d6...`, UGC)
  3. `data/external/raw/mahacet_home.html`, `ugc_home.html`, `nta_home.html`, `ugc_*.html`
- **Academic Years Collected:** 2025 (DoHE INI), 2026 (UGC Approved Autonomous Colleges as on 30.06.2026)
- **Total Unique Official Institutions Validated & Imported:** `1,945` (`OFFICIAL_BUT_PARTIAL`: verified official name, state, city, affiliating university, and source URL; missing official tuition fees, placement packages, and exam cutoffs in those directories).
- **Synthetic Demo Records Preserved Separately:** `47` colleges, `11,925` cutoffs, `250` students, `6,000` admission records (`SYNTHETIC_DEMO`), archived in `data/archive_synthetic/`.
