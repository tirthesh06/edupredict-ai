# Real Data Source Register (Phase 2 Updated)

| Source Name | URL | HTTP Status | Access Type | Collected / Status |
| :--- | :--- | :--- | :--- | :--- |
| **Maharashtra CET Cell (FE 2024 CAP Round 1, 2, 3 & AI)** | `https://fe2025.mahacet.org/2024/` | 200 | Direct Official PDFs (4,657 pages total) | **Downloaded & Parsed**: `354` Engineering Colleges, `79,350` official cutoff rows (`VERIFIED_OFFICIAL`) |
| **Maharashtra CET Cell (FE 2023 & 2022 CAP Round 1)** | `https://fe2025.mahacet.org/2023/`, `2022/` | 200 | Direct Official PDFs (2,834 pages total) | **Downloaded** (`2023ENGG_CAP1_CutOff.pdf`, `2022ENGG_CAP1_CutOff.pdf`) |
| **Ministry of Education (DoHE) — Institutions of National Importance** | `https://www.dohe-education.gov.in/static/uploads/2026/01/9de3a363f1e3ca10e9645b323f76738e.pdf` | 200 | Direct Official PDF (37 pages) | **Imported**: `124` unique INI records (`OFFICIAL_BUT_PARTIAL`) |
| **UGC — Approved Autonomous Colleges (as on 30.06.2026)** | `https://www.ugc.gov.in/pdfnews/8688705_List-of-Autonomous-Colleges.pdf` | 200 | Direct Official PDF (80 pages) | **Imported**: `1,821` unique college records across 26 states (`OFFICIAL_BUT_PARTIAL`) |
| **AISHE Portal** | `https://aishe.gov.in/` | 200 | PDF Reports on S3WaaS | Probed; 4 official report PDFs linked |
| **JoSAA Portal & Admissions** | `https://josaa.nic.in/`, `https://josaa.admissions.nic.in/` | 200 | ASP.NET Interactive / CAPTCHA-gated | Requires authorized manual browser export for round-wise OR/CR |
| **NIRF Official Portal (2021–2024)** | `https://www.nirfindia.org/` | 403 | WAF / Anti-bot restricted | Blocked programmatic download (`HTTP 403`) |
| **MCC Medical Counselling** | `https://mcc.nic.in/` | 403 | WAF restricted | Blocked (`HTTP 403`) |
| **data.gov.in OGD** | `https://data.gov.in/` | 403 | WAF / API-key gated | Blocked (`HTTP 403`) |
| **AICTE India** | `https://www.aicte-india.org/` | None | ConnectTimeoutError | Timed out during automated probe |
