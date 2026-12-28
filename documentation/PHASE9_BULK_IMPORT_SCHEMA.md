# Phase 9 — Bulk Import Framework Schema (`scripts/data_pipeline/bulk_importer.py`)

- **Supported Formats:** `.csv`, `.xlsx`, `.xls`, `.json`, `.pdf` (via `pypdf`).
- **Auto-Detected Schemas:**
  - `josaa_orcr`: requires `Institute`, `Academic Program`, `Opening Rank`, `Closing Rank` (`0 < Opening <= Closing`).
  - `mahacet_cutoff`: requires `dte_code`, `closing_rank`, `cutoff_score`.
  - `college_directory`: requires `college_name` (or `institution_name`), `state`.
- **Safety Guarantees:** Preserves raw files, computes SHA-256 checksum, flags rejected rows separately, deduplicates before DB write, and performs dry-run before UPSERT.
