# Phase 4 — JoSAA Missing Data & Manual Export Instructions

## Why Official JoSAA OR-CR Data Is Currently `0`
JoSAA's official Opening & Closing Rank pages (`openingclosingrankarchieve.aspx` and `currentorcr.aspx`) are ASP.NET WebForms applications requiring interactive dropdown selections and `__VIEWSTATE`/`__EVENTVALIDATION` postbacks. No static bulk CSV/Excel/PDF OR-CR files are exposed.

## Exact Manual Export Steps for the User
1. Open `https://josaa.admissions.nic.in/applicant/seatmatrix/openingclosingrankarchieve.aspx` in your browser.
2. Select **Year** (e.g. `2024`, `2023`, `2022`), **Round No** (`1`–`5`/`6`), **Institute Type** (`ALL` or `IIT`/`NIT`/`IIIT`/`GFTI`), **Institute Name** (`ALL`), **Academic Program** (`ALL`), and **Seat Type / Category** (`ALL`), then submit.
3. Export/save the resulting table as CSV or Excel (`.csv` / `.xlsx`) with columns:
   `Institute, Academic Program Name, Quota, Seat Type, Gender, Opening Rank, Closing Rank, Year, Round`
4. Place the exported file(s) into `d:\EDUPREDICT AI\edupredict-ai\data\external\josaa\raw\`.
5. Run `python scripts/data_pipeline/phase4_josaa_pipeline.py` to validate and import them with `verification_status = VERIFIED_OFFICIAL_JOSAA`.
