# Phase 2 — Database Audit Report

## 1. Colleges Table Breakdown (Total: 1,992)
| data_source | verification_status | count |
| :--- | :--- | ---: |
| `OFFICIAL_DOHE_INI_2025` | `OFFICIAL_BUT_PARTIAL` | 124 |
| `OFFICIAL_UGC_2026` | `OFFICIAL_BUT_PARTIAL` | 1821 |
| `SYNTHETIC_DEMO` | `SYNTHETIC_DEMO` | 47 |

## 2. Origin of the 47 Pre-Existing Records
All **47** pre-existing records in `colleges` come from `data/sample/sample_colleges.csv` (seeded at app startup via `backend/app/database/seed.py`) and are explicitly labelled `data_source = 'SYNTHETIC_DEMO'` and `verification_status = 'SYNTHETIC_DEMO'`.

### Sample of Pre-Existing `SYNTHETIC_DEMO` Colleges (First 10 of 47)
| id | college_code | college_name | city | state | entrance_exam |
| ---: | :--- | :--- | :--- | :--- | :--- |
| 1 | `COEP-MH-01` | COEP Technological University | Pune | Maharashtra | MHT CET |
| 2 | `VJTI-MH-02` | VJTI Mumbai | Mumbai | Maharashtra | MHT CET |
| 3 | `ICT-MH-03` | ICT Mumbai | Mumbai | Maharashtra | MHT CET |
| 4 | `SPIT-MH-04` | SPIT Mumbai | Mumbai | Maharashtra | MHT CET |
| 5 | `PICT-MH-05` | PICT Pune | Pune | Maharashtra | MHT CET |
| 6 | `WCE-MH-06` | Walchand College of Engineering | Sangli | Maharashtra | MHT CET |
| 7 | `DJS-MH-07` | DJ Sanghvi College of Engineering | Mumbai | Maharashtra | MHT CET |
| 8 | `VITP-MH-08` | VIT Pune | Pune | Maharashtra | MHT CET |
| 9 | `CCEW-MH-09` | Cummins College of Engineering | Pune | Maharashtra | MHT CET |
| 10 | `PCCOE-MH-10` | PCCOE Pune | Pune | Maharashtra | MHT CET |

## 3. Other Tables Provenance
- `admission_cutoffs`: [('SYNTHETIC_DEMO', 11925)]
- `admission_records`: [('SYNTHETIC_DEMO', 1000)]
- `students`: [('SYNTHETIC_DEMO', 100), ('USER_REGISTERED', 5)]

## 4. Audit Conclusion
- **No synthetic record is masquerading as official.** All 47 legacy/demo records carry `SYNTHETIC_DEMO`.
- **All 1,945 official records** (`125` DoHE INI + `1,820+` UGC Autonomous Colleges after dedup) carry `OFFICIAL_DOHE_INI_2025` or `OFFICIAL_UGC_2026` and `OFFICIAL_BUT_PARTIAL`.