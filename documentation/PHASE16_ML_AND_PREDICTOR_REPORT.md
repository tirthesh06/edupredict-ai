# Phase 16 — Real-Data Machine Learning & Predictor Modes Report

## 1. Predictor Input Modes Implemented (`POST /api/predictions/admission`)
1. **Mode A — Marks (`input_mode="marks"`):** Accepts `marks` without fabricating a rank conversion. Discloses that official marks-to-rank conversion requires NTA/CET Cell normalization and returns verified historical cutoff references.
2. **Mode B — Rank (`input_mode="rank"`):** Accepts official `rank` (MHT-CET Merit Rank, JEE Main AIR, NEET AIR) and classifies verified historical cutoffs into `Safer historical match`, `Possible`, and `Ambitious`.
3. **Mode C — Percentile (`input_mode="percentile"`):** Accepts `percentile` (`0..100`) separately from rank and matches directly against `cutoff_score` (percentile) in `VERIFIED_OFFICIAL` cutoffs.

## 2. ML Model Honesty & Data Provenance
- Existing ML artifacts in `ml/saved_models/` were trained on `SYNTHETIC_DEMO` data (`admission_records`) because verified individual student admission outcome labels are not published in public CAP/JoSAA cutoff PDFs.
- Therefore, ML probability scores are explicitly tagged `SYNTHETIC_DEMO`, while `historical_official_matches` uses only `VERIFIED_OFFICIAL` cutoff records (`26,820` rows).
- `GET /api/colleges` now excludes `SYNTHETIC_DEMO` colleges by default (`verification_status != 'SYNTHETIC_DEMO'`) so students and consultants see only official institutions unless `source_filter=SYNTHETIC_DEMO` or `ALL` is explicitly requested.
