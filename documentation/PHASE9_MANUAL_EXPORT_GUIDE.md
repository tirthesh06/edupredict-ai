# Phase 9 — Manual Export & Bulk Import Guide

1. **JoSAA OR-CR Export:**
   - Export table from `https://josaa.admissions.nic.in/applicant/seatmatrix/openingclosingrankarchieve.aspx` matching [JOSAA_ORCR_TEMPLATE.csv](file:///d:/EDUPREDICT%20AI/edupredict-ai/data/external/josaa/JOSAA_ORCR_TEMPLATE.csv).
   - Place into `data/external/josaa/raw/` and run `python scripts/data_pipeline/phase4_josaa_pipeline.py`.
2. **Any Official CSV / XLSX / JSON Directory:**
   - Run dry-run validation first:
     `python scripts/data_pipeline/bulk_importer.py <path_to_file>`
3. **NIRF / AISHE / AICTE / DMER:**
   - Download official CSV/XLSX/PDF manually in browser, place in `data/external/raw/`, and run `bulk_importer.py`.
