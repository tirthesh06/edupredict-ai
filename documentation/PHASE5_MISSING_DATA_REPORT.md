# Phase 5 — Maharashtra Missing Data Report

The following Maharashtra institution categories do not publish a unified bulk CSV/PDF directory at the probed public URLs and require manual or regulator-specific export:
1. **Medical & Dental (MBBS/BDS):** DMER / MCC (`mcc.nic.in` returned `HTTP 403`).
2. **Law (LLB 3-Yr / 5-Yr), MBA/MMS, MCA, B.Arch, B.Ed, Agriculture, Veterinary, Nursing:** Require individual CET CAP portal exports or university-level affiliated college lists.
3. **Non-Autonomous Arts, Science & Commerce Affiliated Colleges:** Require AISHE (`dashboard.aishe.gov.in`, SSL/SPA) or state university directory exports.
4. **Official Tuition Fees & Placement Median Salaries:** Not included in DTE/CET cutoff PDFs (`tuition_fees = 0` / displayed as `"Not published in source"`).
