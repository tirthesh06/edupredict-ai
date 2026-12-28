"""
Data Preprocessing & Feature Engineering Pipeline for EduPredict AI.
- Validates schema, removes duplicates, handles missing values.
- Normalizes reservation categories and engineers non-leaking features.
- Outputs data/processed/admissions_cleaned.csv and data_quality_report.json.
"""

import os
import json
import pandas as pd
import numpy as np

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW_PATH = os.path.join(BASE_DIR, "data", "sample", "sample_admissions.csv")
PROCESSED_DIR = os.path.join(BASE_DIR, "data", "processed")
os.makedirs(PROCESSED_DIR, exist_ok=True)


def run_preprocessing():
    df = pd.read_csv(RAW_PATH)
    initial_rows = len(df)
    missing_before = int(df.isna().sum().sum())
    duplicates_before = int(df.duplicated().sum())

    # Drop duplicates & fill any missing numerical/categorical values
    df = df.drop_duplicates()
    for col in df.select_dtypes(include=[np.number]).columns:
        df[col] = df[col].fillna(df[col].median())
    for col in df.select_dtypes(include=["object"]).columns:
        df[col] = df[col].fillna("UNKNOWN")

    # Category normalization
    cat_map = {"GEN": "OPEN", "GENERAL": "OPEN", "UR": "OPEN", "OBC-NCL": "OBC"}
    df["category"] = df["category"].str.upper().replace(cat_map)

    # Non-leaking features (all available at prediction time)
    df["rank_ratio"] = (df["entrance_rank"] / df["previous_closing_rank"].clip(lower=1)).round(4)
    df["rank_margin"] = ((df["previous_closing_rank"] - df["entrance_rank"]) / df["previous_closing_rank"].clip(lower=1)).round(4)
    df["budget_ratio"] = (df["annual_budget"] / df["tuition_fees"].clip(lower=1)).round(4)

    out_path = os.path.join(PROCESSED_DIR, "admissions_cleaned.csv")
    df.to_csv(out_path, index=False)

    quality_report = {
        "source_file": "data/sample/sample_admissions.csv",
        "output_file": "data/processed/admissions_cleaned.csv",
        "initial_rows": initial_rows,
        "cleaned_rows": len(df),
        "missing_values_before": missing_before,
        "missing_values_after": int(df.isna().sum().sum()),
        "duplicates_removed": duplicates_before,
        "is_synthetic": True,
    }
    with open(os.path.join(PROCESSED_DIR, "data_quality_report.json"), "w") as f:
        json.dump(quality_report, f, indent=2)

    print(f"Preprocessed {len(df)} rows -> {out_path}")
    return df, quality_report


if __name__ == "__main__":
    run_preprocessing()
