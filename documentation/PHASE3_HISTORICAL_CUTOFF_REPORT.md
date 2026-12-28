# Phase 3 — Historical MHT-CET Cutoff Report

## 1. Downloaded & Parsed Official PDFs (`fe2025.mahacet.org`)
| Academic Year | Round | Quota | Source File | Raw Parsed Rows | Valid Unique Records |
| :--- | :--- | :--- | :--- | ---: | ---: |
| 2022 | Round 1 | Maharashtra State | `2022ENGG_CAP1_CutOff.pdf` | 21,346 | 4,038 |
| 2023 | Round 1 | Maharashtra State | `2023ENGG_CAP1_CutOff.pdf` | 24,023 | 4,414 |
| 2024 | Round 1 | All India | `2024ENGG_CAP1_AI_CutOff.pdf` | 914 | 908 |
| 2024 | Round 1 | Maharashtra State | `2024ENGG_CAP1_CutOff.pdf` | 31,781 | 4,554 |
| 2024 | Round 2 | Maharashtra State | `2024ENGG_CAP2_CutOff.pdf` | 30,834 | 4,124 |
| 2024 | Round 3 | Maharashtra State | `2024ENGG_CAP3_CutOff.pdf` | 16,735 | 3,622 |
| **Total** | — | — | **6 Official PDFs** | **125,633** | **21,660** |

## 2. Validation & Database Import Summary
- **Rejected Rows:** `87` (saved to `data/external/parsed/phase3_mahacet_cutoffs_rejected.csv`)
- **Unique Official DTE Colleges Imported:** `361` (`OFFICIAL-DTE-XXXXX`)
- **Unique Official Cutoffs Imported:** `21,418` (`242` cross-quota duplicates skipped idempotently)
- **Database Totals After Import:** `2,353` colleges (`2,306` official + `47` `SYNTHETIC_DEMO`) and `33,343` cutoff records (`21,418` `VERIFIED_OFFICIAL` + `11,925` `SYNTHETIC_DEMO`).
- **Idempotency Verified:** Re-running `scripts/data_pipeline/phase3_safe_import.py` inserted `0` duplicate colleges or cutoffs.
