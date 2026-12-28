"""
Actual ML Training, Chronological Evaluation & Artifact Registration Pipeline.
Trains:
1. Logistic Regression (baseline)
2. Decision Tree
3. Random Forest
4. Gradient Boosting
5. K-Means Clustering (student profile segmentation)
6. Collaborative Filtering (SVD on College-Branch admission affinity)

Uses chronological split (train: 2021-2024, test: 2025) to avoid temporal data leakage.
"""

import os
import sys
import json
import time
from datetime import datetime, timezone

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PY_PKG_DIR = os.path.join(BASE_DIR, "py_packages")
if os.path.isdir(PY_PKG_DIR) and PY_PKG_DIR not in sys.path:
    sys.path.insert(0, PY_PKG_DIR)

import joblib
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(BASE_DIR, "ml", "preprocessing"))
sys.path.insert(0, os.path.join(BASE_DIR, "ml", "training"))
from preprocess import run_preprocessing
from ml_algorithms import (
    FeatureEncoder, NumPyLogisticRegression, NumPyDecisionTree,
    NumPyRandomForest, NumPyGradientBoosting, NumPyKMeans, compute_metrics
)

SAVED_MODELS_DIR = os.path.join(BASE_DIR, "ml", "saved_models")
REPORTS_DIR = os.path.join(BASE_DIR, "ml", "reports")
os.makedirs(SAVED_MODELS_DIR, exist_ok=True)
os.makedirs(REPORTS_DIR, exist_ok=True)

FEATURE_COLS = [
    "entrance_exam", "category", "gender", "counselling_round",
    "domicile_match", "rank_ratio", "rank_margin", "budget_ratio",
    "nirf_ranking", "placement_rate", "hostel_required",
]
CAT_COLS = ["entrance_exam", "category", "gender", "counselling_round"]
NUM_COLS = ["domicile_match", "rank_ratio", "rank_margin", "budget_ratio", "nirf_ranking", "placement_rate", "hostel_required"]


def train_all():
    df, _ = run_preprocessing()

    train_df = df[df["academic_year"] <= 2024].copy()
    test_df = df[df["academic_year"] == 2025].copy()

    encoder = FeatureEncoder(NUM_COLS, CAT_COLS)
    X_train = encoder.fit_transform(train_df[FEATURE_COLS])
    X_test = encoder.transform(test_df[FEATURE_COLS])
    y_train = train_df["admitted"].astype(int).values
    y_test = test_df["admitted"].astype(int).values

    classifiers = [
        ("logistic_regression", "Logistic Regression", NumPyLogisticRegression(reg=1.0, max_iter=300)),
        ("decision_tree", "Decision Tree", NumPyDecisionTree(max_depth=6, min_samples_leaf=15)),
        ("random_forest", "Random Forest", NumPyRandomForest(n_estimators=25, max_depth=8, min_samples_leaf=12)),
        ("gradient_boosting", "Gradient Boosting", NumPyGradientBoosting(n_estimators=35, learning_rate=0.12, max_depth=4)),
    ]

    manifest = {
        "version": "v1.0",
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "dataset_version": "sample_admissions.csv (SYNTHETIC_DEMO)",
        "split_strategy": "Chronological (Train: 2021-2024, Test: 2025)",
        "train_records": len(train_df),
        "test_records": len(test_df),
        "feature_columns": FEATURE_COLS,
        "models": {},
        "best_model": None,
    }

    eval_list = []
    best_key = None
    best_auc = -1.0

    for key, display_name, clf in classifiers:
        t0 = time.time()
        clf.fit(X_train, y_train)
        elapsed = time.time() - t0

        y_pred = clf.predict(X_test)
        y_prob = clf.predict_proba(X_test)[:, 1]
        m = compute_metrics(y_test, y_pred, y_prob)
        m.update({"key": key, "display_name": display_name, "train_time_sec": round(elapsed, 3)})
        eval_list.append(m)

        model_dir = os.path.join(SAVED_MODELS_DIR, key)
        os.makedirs(model_dir, exist_ok=True)
        rel_artifact = os.path.join("ml", "saved_models", key, "model.joblib").replace("\\", "/")
        joblib.dump({"encoder": encoder, "model": clf}, os.path.join(BASE_DIR, rel_artifact))

        manifest["models"][key] = {
            "display_name": display_name,
            "artifact_path": rel_artifact,
            "metrics": m,
        }
        if m["roc_auc"] > best_auc:
            best_auc = m["roc_auc"]
            best_key = key

    manifest["best_model"] = best_key

    # Model 5: K-Means Clustering
    sdf = pd.read_csv(os.path.join(BASE_DIR, "data", "sample", "sample_students.csv"))
    c_raw = sdf[["entrance_score", "entrance_rank", "annual_budget"]].astype(float).values
    c_norm = (c_raw - c_raw.mean(axis=0)) / np.where(c_raw.std(axis=0) < 1e-8, 1.0, c_raw.std(axis=0))
    kmeans = NumPyKMeans(n_clusters=4)
    labels = kmeans.fit_predict(c_norm)
    os.makedirs(os.path.join(SAVED_MODELS_DIR, "kmeans"), exist_ok=True)
    joblib.dump(kmeans, os.path.join(SAVED_MODELS_DIR, "kmeans", "model.joblib"))

    # Model 6: Collaborative Filtering (SVD)
    pivot = df.pivot_table(index="college_id", columns="branch", values="admitted", aggfunc="mean", fill_value=0.0)
    U, S, Vt = np.linalg.svd(pivot.values, full_matrices=False)
    n_comp = min(8, len(S))
    os.makedirs(os.path.join(SAVED_MODELS_DIR, "collaborative_filtering"), exist_ok=True)
    joblib.dump(
        {"U": U[:, :n_comp], "S": S[:n_comp], "Vt": Vt[:n_comp, :], "college_ids": list(pivot.index)},
        os.path.join(SAVED_MODELS_DIR, "collaborative_filtering", "model.joblib"),
    )

    with open(os.path.join(SAVED_MODELS_DIR, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)

    report = {
        "status": "trained",
        "trained_at": manifest["trained_at"],
        "dataset_version": manifest["dataset_version"],
        "split_strategy": manifest["split_strategy"],
        "train_records": len(train_df),
        "test_records": len(test_df),
        "best_model": best_key,
        "models": eval_list,
        "unsupervised_models": {
            "kmeans_clustering": {
                "clusters": 4,
                "records": len(sdf),
                "cluster_sizes": [int(np.sum(labels == k)) for k in range(4)],
                "artifact_path": "ml/saved_models/kmeans/model.joblib",
            },
            "collaborative_filtering_svd": {
                "latent_components": n_comp,
                "colleges_indexed": len(pivot.index),
                "artifact_path": "ml/saved_models/collaborative_filtering/model.joblib",
            },
        },
        "limitations": [
            "Models are trained on clearly labelled SYNTHETIC_DEMO data (6,000 records) rather than official JoSAA/MHT-CET/MCC logs.",
            "Admission probabilities represent historical statistical likelihoods and never guarantee seat allotment.",
        ],
    }

    with open(os.path.join(REPORTS_DIR, "evaluation_report.json"), "w") as f:
        json.dump(report, f, indent=2)

    print(f"Training complete! Best model: {best_key} (ROC-AUC={best_auc:.4f})")
    for m in eval_list:
        print(f"  - {m['display_name']}: Acc={m['accuracy']}, Prec={m['precision']}, Rec={m['recall']}, F1={m['f1_score']}, AUC={m['roc_auc']}")


if __name__ == "__main__":
    train_all()
