# Phase 9 — Blocked & Interactive Source Audit

| Source | Status / Control | Browser Result | Automated Result |
| :--- | :--- | :--- | :--- |
| **Maharashtra MBA/MMS CAP 2025** (`mba2025.mahacet.org.in`) | Public HTML + `downloaddoc.php` | **UNBLOCKED** (`372` institutes + 407-page CAP1 PDF downloaded) | Imported `372` colleges & `4,166` cutoffs |
| **Gondwana University, Gadchiroli** (`unigug.ac.in/affcol`) | Scanned Marathi PDF (`College List 219.pdf`, 9 pages, 4.05 MB) | **Downloaded** (`College_List_219_1.pdf`) | Scanned image PDF — requires OCR/manual transcription |
| **JoSAA / CSAB** (`josaa.admissions.nic.in`) | ASP.NET WebForms (`__VIEWSTATE`) | Interactive postback required | `0` rows (awaiting manual CSV/XLSX export) |
| **NIRF / MCC / data.gov.in** | WAF (`HTTP 403`) | Blocked programmatic HTTP | `0` rows (requires manual download) |
| **AISHE / AICTE** | SSL error / timeout | SPA / timeout | `0` rows (requires manual export) |
