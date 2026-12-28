# Missing Data & Access Limitations Report (Phase 2 Updated)

1. **JoSAA (IIT / NIT / IIIT / GFTI) Opening & Closing Ranks:**
   - **Status:** Requires manual browser export (`josaa.admissions.nic.in` uses ASP.NET ViewState/CAPTCHA).
2. **NIRF Rankings, Fees & Placement Median Salaries:**
   - **Status:** `nirfindia.org` returned `HTTP 403` to automated HTTP requests. No official fee or placement salary records were imported (`0` official fee/placement records).
3. **NEET (MCC) & CUET Cutoffs:**
   - **Status:** `mcc.nic.in` returned `HTTP 403`; NTA CUET portals do not publish a unified bulk cutoff CSV.
4. **AICTE Approved Institutions & AISHE Unit-Level CSVs:**
   - **Status:** `www.aicte-india.org` timed out; `dashboard.aishe.gov.in` failed SSL verification (`aishe.gov.in` hosts summary PDFs only).
5. **MHT-CET 2024 All India (`2024ENGG_CAP1_AI_CutOff.pdf`) & 2022–2023 Cutoffs:**
   - **Status:** PDFs downloaded (`129` pages AI + `2,834` pages 2022/2023); parser tuned for 2024 MH Round 1–3 (`79,350` rows) and ready to extend to AI/2022/2023 formats in Phase 3.
