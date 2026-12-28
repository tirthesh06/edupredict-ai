from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.config import get_db
from app.models.models import AdmissionCutoff, PredictionHistory, CollegeRecommendation, User
from app.schemas.schemas import PredictionRequest, RecommendationRequest
from app.auth.security import get_current_user
from app.recommendations.engine import recommend_colleges
from app.ml.predictor import predictor_service

router = APIRouter(prefix="/api", tags=["Predictions & Recommendations"])


@router.post("/predictions/admission")
def predict_admission(
    payload: PredictionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    mode = (payload.input_mode or "rank").lower()
    effective_rank = payload.rank or 25000
    effective_score = payload.percentile if mode == "percentile" and payload.percentile is not None else (
        payload.marks if mode == "marks" and payload.marks is not None else payload.score
    )

    recs = recommend_colleges(
        db=db,
        entrance_exam=payload.entrance_exam,
        score=effective_score,
        rank=effective_rank,
        category=payload.category,
        gender=payload.gender,
        home_state=payload.home_state,
        preferred_branch=payload.preferred_branch,
        preferred_state=payload.preferred_location,
        preferred_city=payload.preferred_location,
        budget=payload.budget,
        hostel_required=payload.hostel_required,
        counselling_round=payload.counselling_round,
    )

    # Real-data historical cutoff matching (never fabricated; separated by mode)
    official_q = db.query(AdmissionCutoff).filter(
        AdmissionCutoff.verification_status == "VERIFIED_OFFICIAL",
        AdmissionCutoff.entrance_exam.ilike(f"%{payload.entrance_exam}%"),
    )
    if payload.preferred_branch:
        official_q = official_q.filter(AdmissionCutoff.branch.ilike(f"%{payload.preferred_branch}%"))
    official_matches = []
    for c in official_q.order_by(AdmissionCutoff.academic_year.desc(), AdmissionCutoff.closing_rank.asc()).limit(15).all():
        tier = "Possible"
        if mode == "percentile" and payload.percentile is not None and c.cutoff_score is not None:
            diff = payload.percentile - c.cutoff_score
            tier = "Safer historical match" if diff >= 1.5 else ("Possible" if diff >= -1.5 else "Ambitious")
        elif mode == "rank" and payload.rank is not None and c.closing_rank is not None:
            ratio = payload.rank / max(1, c.closing_rank)
            tier = "Safer historical match" if ratio <= 0.85 else ("Possible" if ratio <= 1.15 else "Ambitious")
        elif mode == "marks":
            tier = "Historical Reference (Marks-to-rank requires official normalization)"
        official_matches.append({
            "college_name": c.college_name,
            "college_code": c.college_code,
            "branch": c.branch,
            "academic_year": c.academic_year,
            "counselling_round": c.counselling_round,
            "category": c.category,
            "seat_quota": c.seat_quota,
            "closing_rank": c.closing_rank,
            "cutoff_percentile": c.cutoff_score,
            "match_tier": tier,
            "data_source": c.data_source,
            "verification_status": c.verification_status,
        })

    all_items = recs["safe"] + recs["target"] + recs["dream"]
    if all_items:
        top_probs = sorted([x["admission_probability"] for x in all_items], reverse=True)[:3]
        overall_prob = round(sum(top_probs) / len(top_probs), 1)
        closing_ranks = [x["closing_rank_2025"] for x in all_items]
        cutoff_range = f"{min(closing_ranks):,} - {max(closing_ranks):,}"
    else:
        overall_prob = 25.0
        cutoff_range = "N/A"

    if overall_prob >= 70:
        eligibility = "High Eligibility (Strong Safe & Target Options)"
    elif overall_prob >= 45:
        eligibility = "Moderate Eligibility (Target & Dream Options)"
    else:
        eligibility = "Competitive (Focus on Target/Safe Alternatives)"

    mode_note = (
        "Marks mode: official marks-to-rank conversion is not fabricated; showing historical cutoff references with uncertainty."
        if mode == "marks"
        else f"Evaluated in {mode} mode."
    )
    explanation = (
        f"{mode_note} Evaluated {recs['total_evaluated']} {payload.entrance_exam} combinations "
        f"({payload.category} category) and {len(official_matches)} verified official historical cutoffs."
    )

    db.add(PredictionHistory(
        user_id=current_user.id,
        student_id=payload.student_id,
        entrance_exam=payload.entrance_exam,
        score=effective_score,
        rank=effective_rank,
        category=payload.category,
        preferred_branch=payload.preferred_branch,
        predicted_probability=overall_prob,
        eligibility_status=eligibility,
        model_version=predictor_service.model_version,
    ))
    db.commit()

    return {
        "input_mode": mode,
        "estimated_admission_probability": overall_prob,
        "expected_cutoff_range": cutoff_range,
        "admission_eligibility": eligibility,
        "explanation": explanation,
        "model_version": predictor_service.model_version,
        "model_metrics": predictor_service.metrics,
        "data_year": 2025,
        "data_source": "SYNTHETIC_DEMO (ML model) + VERIFIED_OFFICIAL (historical_official_matches)",
        "dream_colleges": recs["dream"][:5],
        "target_colleges": recs["target"][:5],
        "safe_colleges": recs["safe"][:5],
        "historical_official_matches": official_matches,
        "disclaimer": recs["disclaimer"],
    }


@router.get("/predictions/history")
def prediction_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(PredictionHistory)
    if current_user.role == "student":
        q = q.filter(PredictionHistory.user_id == current_user.id)
    return q.order_by(PredictionHistory.id.desc()).limit(30).all()


@router.post("/recommendations/colleges")
def get_recommendations(
    payload: RecommendationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    recs = recommend_colleges(
        db=db,
        entrance_exam=payload.entrance_exam,
        score=payload.score,
        rank=payload.rank,
        category=payload.category,
        gender=payload.gender,
        home_state=payload.home_state,
        preferred_branch=payload.preferred_branch,
        preferred_state=payload.preferred_state,
        preferred_city=payload.preferred_city,
        budget=payload.budget,
        hostel_required=payload.hostel_required,
        placement_preference=payload.placement_preference,
    )
    # Persist top 3 recommendations
    for item in (recs["dream"][:1] + recs["target"][:1] + recs["safe"][:1]):
        db.add(CollegeRecommendation(
            student_id=payload.student_id,
            user_id=current_user.id,
            college_id=item["college_id"],
            branch=item["branch"],
            tier=item["tier"],
            probability=item["admission_probability"],
            reason=item["reason"],
        ))
    db.commit()
    return recs


@router.get("/recommendations/history")
def recommendation_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(CollegeRecommendation)
    if current_user.role == "student":
        q = q.filter(CollegeRecommendation.user_id == current_user.id)
    return q.order_by(CollegeRecommendation.id.desc()).limit(30).all()
