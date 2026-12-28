import os
import sys
import json
import joblib
import numpy as np
import pandas as pd

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SAVED_MODELS_DIR = os.path.join(BASE_DIR, "ml", "saved_models")
TRAIN_DIR = os.path.join(BASE_DIR, "ml", "training")
if TRAIN_DIR not in sys.path:
    sys.path.insert(0, TRAIN_DIR)


class AdmissionPredictorService:
    def __init__(self):
        self.encoder = None
        self.model = None
        self.model_name = None
        self.model_version = "unloaded"
        self.metrics = {}
        self.load_best_model()

    def load_best_model(self):
        manifest_path = os.path.join(SAVED_MODELS_DIR, "manifest.json")
        if not os.path.exists(manifest_path):
            self.model = None
            self.model_version = "demo-heuristic-fallback (no trained artifact)"
            return

        with open(manifest_path, "r") as f:
            manifest = json.load(f)

        best_key = manifest.get("best_model", "gradient_boosting")
        model_info = manifest.get("models", {}).get(best_key)
        if not model_info:
            return

        artifact_path = os.path.join(BASE_DIR, model_info["artifact_path"])
        if os.path.exists(artifact_path):
            bundle = joblib.load(artifact_path)
            self.encoder = bundle["encoder"]
            self.model = bundle["model"]
            self.model_name = model_info["display_name"]
            self.model_version = f"{best_key}-{manifest.get('version', 'v1.0')}"
            self.metrics = model_info.get("metrics", {})

    def predict_for_college(
        self,
        entrance_exam: str,
        score: float,
        rank: int,
        category: str,
        gender: str,
        home_state: str,
        college_state: str,
        branch: str,
        counselling_round: str,
        previous_closing_rank: int,
        tuition_fees: int,
        annual_budget: int,
        nirf_ranking: int,
        placement_rate: float,
        hostel_required: bool,
    ) -> float:
        if self.model is None or self.encoder is None:
            margin = (previous_closing_rank - rank) / max(1.0, previous_closing_rank)
            prob = 1.0 / (1.0 + np.exp(-3.2 * margin))
            return round(float(np.clip(prob, 0.02, 0.98)), 4)

        domicile_match = 1 if home_state.strip().lower() == college_state.strip().lower() else 0
        rank_ratio = rank / max(1.0, previous_closing_rank)
        rank_margin = (previous_closing_rank - rank) / max(1.0, previous_closing_rank)
        budget_ratio = annual_budget / max(1.0, tuition_fees)

        row = pd.DataFrame([{
            "entrance_exam": entrance_exam,
            "category": category,
            "gender": gender,
            "counselling_round": counselling_round,
            "domicile_match": domicile_match,
            "rank_ratio": rank_ratio,
            "rank_margin": rank_margin,
            "budget_ratio": budget_ratio,
            "nirf_ranking": nirf_ranking or 150,
            "placement_rate": placement_rate or 80.0,
            "hostel_required": 1 if hostel_required else 0,
        }])
        X = self.encoder.transform(row)
        proba = self.model.predict_proba(X)[0][1]
        return round(float(np.clip(proba, 0.01, 0.99)), 4)


predictor_service = AdmissionPredictorService()
