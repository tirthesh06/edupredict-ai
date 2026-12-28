# EduPredict AI — Final Predictor Validation

**Implementation:** `backend/app/api/predictions.py` (`POST /api/predictions/admission`)  
**Schema:** `backend/app/schemas/schemas.py` (`PredictionRequest`)

## Validated Input Modes
1. **Mode A (`input_mode="marks"`):** Uses `payload.marks` directly and explicitly discloses: *"Marks mode: official marks-to-rank conversion is not fabricated; showing historical cutoff references with uncertainty."*
2. **Mode B (`input_mode="rank"`):** Evaluates `payload.rank` against `VERIFIED_OFFICIAL` `AdmissionCutoff.closing_rank` and classifies each match as `Safer historical match` (`<= 0.85x`), `Possible` (`<= 1.15x`), or `Ambitious` (`> 1.15x`).
3. **Mode C (`input_mode="percentile"`):** Evaluates `payload.percentile` against `VERIFIED_OFFICIAL` `AdmissionCutoff.cutoff_score` (`>= +1.5` Safer, `>= -1.5` Possible, else Ambitious).

## Honesty & Provenance Guarantees
- `historical_official_matches` filters strictly on `AdmissionCutoff.verification_status == "VERIFIED_OFFICIAL"`.
- No admission guarantee is returned; no marks-to-rank conversion is fabricated.
- Legacy ML probability artifacts in `ml/saved_models/` remain tagged `SYNTHETIC_DEMO` and are never presented as official outcomes.
