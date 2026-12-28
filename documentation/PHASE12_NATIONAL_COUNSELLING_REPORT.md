# Phase 12 — National Admission & Counselling Data Report

## 1. Verified Official Cutoffs Currently in Database

- **Total Verified Official Cutoffs:** `26820` (`0` JoSAA, `0` NEET/MCC)
- **Synthetic Demo Cutoffs (Isolated):** `11925`

| Exam | Academic Year | Verified Records |
|---|---|---|
| JEE Main (MHT-CET AI) | 2024 | 574 |
| MAH-MBA/MMS CET | 2025 | 4166 |
| MHT CET | 2022 | 4038 |
| MHT CET | 2023 | 4414 |
| MHT CET | 2024 | 12300 |
| MHT CET (AI) | 2024 | 92 |
| MHT CET (Pharmacy) | 2024 | 1236 |

## 2. National Counselling Portal Probes

| Source | URL | HTTP | ASP.NET Postback | Status |
|---|---|---|---|---|
| JoSAA Portal | https://josaa.nic.in/ | 200 | False | ACCESSIBLE |
| JoSAA OR-CR Archive | https://josaa.admissions.nic.in/applicant/SeatAllotmentResult/CurrentORCR.aspx | 200 | True | MANUAL_ACTION_REQUIRED |
| CSAB Special Round | https://csab.nic.in/ | 200 | False | ACCESSIBLE |
| MCC NEET UG | https://mcc.nic.in/ug-medical-counselling/ | 200 | False | ACCESSIBLE |
| NTA JEE Main | https://jeemain.nta.nic.in/ | 200 | False | ACCESSIBLE |
| NTA CUET UG | https://exams.nta.ac.in/CUET-UG/ | ERR | False | BLOCKED |
| Maharashtra CET Cell | https://cetcell.mahacet.org/ | 200 | False | ACCESSIBLE |

## 3. Manual Export Workflow for JoSAA & MCC

- **JoSAA OR-CR:** Visit `https://josaa.admissions.nic.in/applicant/SeatAllotmentResult/CurrentORCR.aspx`, select Year/Round/Institute Type/Program, export/save table as CSV matching `data/templates/josaa_orcr_import_template.csv`, and run the Phase 9 bulk importer (`backend/app/services/bulk_importer.py`).
- **Honest Disclosure:** Because JoSAA (`0` records) and MCC/NEET (`0` records) do not expose static unauthenticated CSV/XLSX bulk exports, EduPredict AI reports `0` official cutoffs for them rather than fabricating data.
