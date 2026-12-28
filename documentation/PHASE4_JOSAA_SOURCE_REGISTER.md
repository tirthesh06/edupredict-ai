# Phase 4 — JoSAA & CSAB Official Source Register

| Source Name | URL | HTTP Status | Access Control / Finding |
| :--- | :--- | :--- | :--- |
| **JoSAA Main Portal** | `https://josaa.nic.in/` | 200 | Public informational portal; links to Business Rules & Eligibility PDFs |
| **JoSAA Business Rules 2025 PDF** | `https://cdnbbsr.s3waas.gov.in/s313111c20aee51aeb480ecbd988cd8cc9/uploads/2025/05/2025062021.pdf` | 200 | **Downloaded** (`data/external/josaa/raw/josaa_business_rules_2025.pdf`) |
| **JoSAA Special Eligibility 2025 PDF** | `https://cdnbbsr.s3waas.gov.in/s313111c20aee51aeb480ecbd988cd8cc9/uploads/2025/05/2025060767.pdf` | 200 | **Downloaded** (`data/external/josaa/raw/josaa_special_eligibility_2025.pdf`) |
| **JoSAA OR-CR Archive** | `https://josaa.admissions.nic.in/applicant/seatmatrix/openingclosingrankarchieve.aspx` | 200 | **Blocked for bulk automation**: ASP.NET WebForms (`__VIEWSTATE` + interactive dropdown postbacks) |
| **JoSAA Current OR-CR** | `https://josaa.admissions.nic.in/Applicant/SeatAllotmentResult/currentorcr.aspx` | 200 | **Blocked for bulk automation**: ASP.NET WebForms interactive postbacks |
| **JoSAA Seat Matrix** | `https://josaa.admissions.nic.in/applicant/seatmatrix/seatmatrixinfo.aspx` | 200 | **Blocked for bulk automation**: ASP.NET WebForms interactive postbacks |
| **CSAB Official & Archive** | `https://csab.nic.in/`, `https://csab.nic.in/archive/` | 200 | Public brochures & DASA/NEUT seat matrix PDFs; Special OR-CR uses ASP.NET `.aspx` forms |
