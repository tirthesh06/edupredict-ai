import os
import json
import subprocess
import sys
from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from app.database.config import get_db
from app.models.models import ModelMetadata, ModelTrainingHistory, User
from app.auth.security import require_roles, get_current_user
from app.ml.predictor import predictor_service

router = APIRouter(prefix="/api/ml", tags=["Machine Learning"])

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
EVAL_REPORT_PATH = os.path.join(BASE_DIR, "ml", "reports", "evaluation_report.json")
TRAIN_SCRIPT_PATH = os.path.join(BASE_DIR, "ml", "training", "train_models.py")


@router.get("/models")
def list_models(db: Session = Depends(get_db)):
    if os.path.exists(EVAL_REPORT_PATH):
        with open(EVAL_REPORT_PATH, "r") as f:
            report = json.load(f)
        return report
    return {"status": "not_trained", "models": []}


@router.get("/models/metrics")
def get_model_metrics():
    if os.path.exists(EVAL_REPORT_PATH):
        with open(EVAL_REPORT_PATH, "r") as f:
            return json.load(f)
    return {"status": "not_trained", "models": [], "active_model": predictor_service.model_version}


@router.get("/training-history")
def training_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return db.query(ModelTrainingHistory).order_by(ModelTrainingHistory.id.desc()).limit(25).all()


def _run_training_bg():
    subprocess.run([sys.executable, TRAIN_SCRIPT_PATH], cwd=BASE_DIR, check=False)
    predictor_service.load_best_model()


@router.post("/train")
def trigger_training(
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(["admin"])),
):
    background_tasks.add_task(_run_training_bg)
    db.add(ModelTrainingHistory(
        model_name="All Models (LR, DT, RF, GB, KMeans, CF)",
        status="STARTED",
        records_used=6000,
        duration_seconds=0.0,
        metrics_json="{}",
    ))
    db.commit()
    return {"message": "ML training pipeline started in background", "status": "STARTED"}
