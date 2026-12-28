from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.models import College, AdmissionCutoff
from app.ml.predictor import predictor_service


def recommend_colleges(
    db: Session,
    entrance_exam: str,
    score: float,
    rank: int,
    category: str,
    gender: str,
    home_state: str,
    preferred_branch: str,
    preferred_state: Optional[str] = None,
    preferred_city: Optional[str] = None,
    budget: int = 250000,
    hostel_required: bool = True,
    placement_preference: str = "High Package",
    counselling_round: str = "Round 1",
) -> Dict[str, Any]:
    """
    Personalized Dream / Target / Safe college recommendation engine.
    Respects entrance exam eligibility, category cutoffs, budget, and hostel constraints.
    Never guarantees admission.
    """
    colleges = db.query(College).filter(College.entrance_exam == entrance_exam).all()
    if not colleges:
        return {
            "dream": [],
            "target": [],
            "safe": [],
            "model_version": predictor_service.model_version,
            "disclaimer": "Predictions are statistical estimates based on synthetic/historical cutoff trends and do not guarantee admission.",
        }

    # Fetch latest year (2025) cutoffs for this exam and category
    cutoffs = (
        db.query(AdmissionCutoff)
        .filter(
            AdmissionCutoff.entrance_exam == entrance_exam,
            AdmissionCutoff.academic_year == 2025,
            AdmissionCutoff.category == category,
            AdmissionCutoff.counselling_round == counselling_round,
        )
        .all()
    )
    cutoff_map = {}
    for c in cutoffs:
        cutoff_map[(c.college_id, c.branch.lower())] = c

    dream, target, safe = [], [], []
    pref_branch_lower = preferred_branch.lower()

    for col in colleges:
        branches = [b.strip() for b in col.available_branches.split("|")]
        # Pick best matching branch
        matched_branch = None
        for b in branches:
            if pref_branch_lower in b.lower() or b.lower() in pref_branch_lower:
                matched_branch = b
                break
        if not matched_branch:
            matched_branch = branches[0]

        c_rec = cutoff_map.get((col.id, matched_branch.lower()))
        if not c_rec:
            # fallback to any branch cutoff for this college
            for (cid, _), val in cutoff_map.items():
                if cid == col.id:
                    c_rec = val
                    matched_branch = val.branch
                    break
        if not c_rec:
            continue

        closing_rank = c_rec.closing_rank
        prob = predictor_service.predict_for_college(
            entrance_exam=entrance_exam,
            score=score,
            rank=rank,
            category=category,
            gender=gender,
            home_state=home_state,
            college_state=col.state,
            branch=matched_branch,
            counselling_round=counselling_round,
            previous_closing_rank=closing_rank,
            tuition_fees=col.tuition_fees,
            annual_budget=budget,
            nirf_ranking=col.nirf_ranking or 150,
            placement_rate=col.placement_rate,
            hostel_required=hostel_required,
        )

        # Eligibility & preference scoring
        budget_ok = col.tuition_fees <= budget * 1.15
        hostel_ok = (not hostel_required) or col.hostel_available
        location_match = (
            (preferred_state and col.state.lower() == preferred_state.lower())
            or (preferred_city and col.city.lower() == preferred_city.lower())
        )

        reasons = []
        if rank <= closing_rank:
            reasons.append(f"Your rank ({rank:,}) is within 2025 {category} closing rank ({closing_rank:,}).")
        else:
            reasons.append(f"Your rank ({rank:,}) is above 2025 {category} closing rank ({closing_rank:,}); competitive option.")

        if budget_ok:
            reasons.append(f"Tuition (INR {col.tuition_fees:,}/yr) fits your budget.")
        else:
            reasons.append(f"Tuition (INR {col.tuition_fees:,}/yr) exceeds your stated budget (INR {budget:,}).")

        if hostel_required:
            reasons.append("Hostel available on campus." if col.hostel_available else "On-campus hostel not listed.")
        if location_match:
            reasons.append(f"Matches preferred location ({col.city}, {col.state}).")
        if col.placement_rate >= 90:
            reasons.append(f"Strong placement record ({col.placement_rate}%, avg {col.avg_package_lpa} LPA).")

        # Tier classification (never classify as Safe if not budget/hostel/rank eligible)
        if prob >= 0.72 and rank <= closing_rank * 0.95 and budget_ok and hostel_ok:
            tier = "Safe"
        elif prob >= 0.40 and rank <= closing_rank * 1.25:
            tier = "Target"
        else:
            tier = "Dream"

        item = {
            "college_id": col.id,
            "college_name": col.college_name,
            "college_code": col.college_code,
            "city": col.city,
            "state": col.state,
            "institution_type": col.institution_type,
            "branch": matched_branch,
            "entrance_exam": entrance_exam,
            "closing_rank_2025": closing_rank,
            "cutoff_score_2025": c_rec.cutoff_score,
            "tuition_fees": col.tuition_fees,
            "nirf_ranking": col.nirf_ranking,
            "placement_rate": col.placement_rate,
            "avg_package_lpa": col.avg_package_lpa,
            "hostel_available": col.hostel_available,
            "admission_probability": round(prob * 100, 1),
            "tier": tier,
            "reason": " ".join(reasons),
            "data_source": col.data_source,
        }

        if tier == "Dream":
            dream.append(item)
        elif tier == "Target":
            target.append(item)
        else:
            safe.append(item)

    dream.sort(key=lambda x: x["admission_probability"], reverse=True)
    target.sort(key=lambda x: x["admission_probability"], reverse=True)
    safe.sort(key=lambda x: x["admission_probability"], reverse=True)

    return {
        "dream": dream[:8],
        "target": target[:8],
        "safe": safe[:8],
        "total_evaluated": len(dream) + len(target) + len(safe),
        "model_version": predictor_service.model_version,
        "disclaimer": "Predictions and tiers are statistical estimates based on historical/synthetic cutoffs and do not guarantee admission.",
    }
