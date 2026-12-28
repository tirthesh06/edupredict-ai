"""
Phase 3 Step 1, 2 & 3: Historical MHT-CET Parsing (2022, 2023, 2024 MH + 2024 AI),
Validation, Deduplication & Dry-Run Report.
"""

import os
import re
import json
from datetime import datetime, timezone
import pandas as pd
from pypdf import PdfReader

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW_DIR = os.path.join(BASE_DIR, "data", "external", "raw", "mahacet")
PARSED_DIR = os.path.join(BASE_DIR, "data", "external", "parsed")
DOC_DIR = os.path.join(BASE_DIR, "documentation")

MH_FILES = [
    (2022, "Round 1", "Maharashtra State", "2022ENGG_CAP1_CutOff.pdf", "https://fe2025.mahacet.org/2022/2022ENGG_CAP1_CutOff.pdf"),
    (2023, "Round 1", "Maharashtra State", "2023ENGG_CAP1_CutOff.pdf", "https://fe2025.mahacet.org/2023/2023ENGG_CAP1_CutOff.pdf"),
    (2024, "Round 1", "Maharashtra State", "2024ENGG_CAP1_CutOff.pdf", "https://fe2025.mahacet.org/2024/2024ENGG_CAP1_CutOff.pdf"),
    (2024, "Round 2", "Maharashtra State", "2024ENGG_CAP2_CutOff.pdf", "https://fe2025.mahacet.org/2024/2024ENGG_CAP2_CutOff.pdf"),
    (2024, "Round 3", "Maharashtra State", "2024ENGG_CAP3_CutOff.pdf", "https://fe2025.mahacet.org/2024/2024ENGG_CAP3_CutOff.pdf"),
]
AI_FILE = (2024, "Round 1", "All India", "2024ENGG_CAP1_AI_CutOff.pdf", "https://fe2025.mahacet.org/2024/2024ENGG_CAP1_AI_CutOff.pdf")

COLLEGE_RE = re.compile(r"^(\d{4,5})\s*-\s*(.+)$")
CHOICE_RE = re.compile(r"^(\d{8,10})\s*-\s*(.+)$")
RANK_SCORE_RE = re.compile(r"(\d{1,7})\s*\((\d{1,3}\.\d+)\)")


def normalize_category(cat_tok: str) -> str:
    c = cat_tok.upper()
    if "OPEN" in c:
        return "OPEN"
    if "OBC" in c:
        return "OBC"
    if "SC" in c and "SEBC" not in c:
        return "SC"
    if "ST" in c:
        return "ST"
    if "EWS" in c:
        return "EWS"
    if "SEBC" in c:
        return "SEBC"
    if "TFWS" in c:
        return "TFWS"
    return c[:20]


def parse_mh_pdf(year, rnd, quota, fname, url):
    fpath = os.path.join(RAW_DIR, fname)
    reader = PdfReader(fpath)
    colleges = {}
    cutoffs = []

    curr_code, curr_name, curr_status = None, None, ""
    curr_choice, curr_branch, curr_cats = None, None, []

    for page_num, page in enumerate(reader.pages, start=1):
        txt = page.extract_text() or ""
        txt_norm = re.sub(r"(\d{1,7})\s*\n\s*\((\d{1,3}\.\d+)\)", r"\1 (\2)", txt)
        lines = [l.strip() for l in txt_norm.splitlines() if l.strip()]

        for line in lines:
            m_col = COLLEGE_RE.match(line)
            if m_col:
                curr_code = m_col.group(1).zfill(5)
                curr_name = m_col.group(2).strip()
                colleges[curr_code] = {
                    "dte_code": curr_code,
                    "college_name": curr_name,
                    "state": "Maharashtra",
                    "institution_type": curr_status or "Maharashtra Engineering College",
                    "source_url": url,
                    "source_file": fname,
                    "academic_year": year,
                }
                continue

            m_ch = CHOICE_RE.match(line)
            if m_ch:
                curr_choice = m_ch.group(1).zfill(10)
                curr_branch = m_ch.group(2).strip()
                curr_cats = []
                continue

            if line.startswith("Status:"):
                curr_status = line.replace("Status:", "").split("Home University")[0].strip()
                if curr_code and curr_code in colleges:
                    colleges[curr_code]["institution_type"] = curr_status
                continue

            if any(k in line for k in ["GOPENS", "GOPENH", "GOPENO", "LOPENS", "GOBCS", "TFWS", "EWS"]):
                curr_cats = line.split()
                continue

            pairs = RANK_SCORE_RE.findall(line)
            if pairs and curr_code and curr_branch:
                for idx_p, (r_str, p_str) in enumerate(pairs):
                    raw_cat = curr_cats[idx_p] if idx_p < len(curr_cats) else "STATE"
                    cutoffs.append({
                        "dte_code": curr_code,
                        "college_name": curr_name,
                        "choice_code": curr_choice,
                        "branch": curr_branch,
                        "entrance_exam": "MHT CET",
                        "academic_year": year,
                        "counselling_round": rnd,
                        "seat_quota": quota,
                        "category": normalize_category(raw_cat),
                        "raw_category": raw_cat,
                        "closing_rank": int(r_str),
                        "cutoff_score": float(p_str),
                        "source_url": url,
                        "source_file": fname,
                        "pdf_page": page_num,
                        "verification_status": "VERIFIED_OFFICIAL",
                    })

    print(f"Parsed MH {year} {rnd} ({fname}): {len(colleges)} colleges, {len(cutoffs)} raw rows")
    return list(colleges.values()), cutoffs


def parse_ai_pdf(year, rnd, quota, fname, url):
    fpath = os.path.join(RAW_DIR, fname)
    reader = PdfReader(fpath)
    colleges = {}
    cutoffs = []

    # Merge lines per page to handle wrapped Course Name
    ai_row_re = re.compile(
        r"(\d{5})\s*-\s*(.+?)(\d{10})(\d{1,7})\s*\((\d{1,3}\.\d+)\)\s+\d+\s+AI.*?((?:JEE\(Main\)|MHT-CET)[^\s]*)\s*([A-Za-z][A-Za-z0-9\s,&/\-\[\]\(\)\.]+?)(?=\s*\d{5}\s*-|\s*$)"
    )

    for page_num, page in enumerate(reader.pages, start=1):
        txt = re.sub(r"\s+", " ", page.extract_text() or "").strip()
        for m in ai_row_re.finditer(txt):
            dte_code = m.group(1).zfill(5)
            col_name = m.group(2).strip()
            choice_code = m.group(3)
            rank_val = int(m.group(4))
            score_val = float(m.group(5))
            merit_exam = m.group(6).strip()
            branch = re.sub(r"\s+", " ", m.group(7)).strip()

            colleges[dte_code] = {
                "dte_code": dte_code,
                "college_name": col_name,
                "state": "Maharashtra",
                "institution_type": "Maharashtra Engineering College",
                "source_url": url,
                "source_file": fname,
                "academic_year": year,
            }
            cutoffs.append({
                "dte_code": dte_code,
                "college_name": col_name,
                "choice_code": choice_code,
                "branch": branch[:115],
                "entrance_exam": "JEE Main (MHT-CET AI)" if "JEE" in merit_exam else "MHT CET (AI)",
                "academic_year": year,
                "counselling_round": rnd,
                "seat_quota": quota,
                "category": "All India",
                "raw_category": "AI",
                "closing_rank": rank_val,
                "cutoff_score": score_val,
                "source_url": url,
                "source_file": fname,
                "pdf_page": page_num,
                "verification_status": "VERIFIED_OFFICIAL",
            })

    print(f"Parsed AI {year} {rnd} ({fname}): {len(colleges)} colleges, {len(cutoffs)} raw rows")
    return list(colleges.values()), cutoffs


def main():
    all_cols = {}
    all_cuts = []

    for year, rnd, quota, fname, url in MH_FILES:
        cols, cuts = parse_mh_pdf(year, rnd, quota, fname, url)
        for c in cols:
            all_cols[c["dte_code"]] = c
        all_cuts.extend(cuts)

    ai_cols, ai_cuts = parse_ai_pdf(*AI_FILE)
    for c in ai_cols:
        if c["dte_code"] not in all_cols:
            all_cols[c["dte_code"]] = c
    all_cuts.extend(ai_cuts)

    col_df = pd.DataFrame(list(all_cols.values()))
    raw_df = pd.DataFrame(all_cuts)

    # Validation
    valid_mask = (
        raw_df["dte_code"].astype(str).str.match(r"^\d{5}$")
        & raw_df["branch"].notna()
        & (raw_df["branch"].astype(str).str.len() >= 3)
        & (raw_df["closing_rank"] > 0)
        & (raw_df["cutoff_score"] > 0)
        & (raw_df["cutoff_score"] <= 100.0)
        & raw_df["source_file"].notna()
        & raw_df["source_url"].notna()
    )

    rejected_df = raw_df[~valid_mask].copy()
    valid_before_dedup = raw_df[valid_mask].copy()
    valid_df = valid_before_dedup.drop_duplicates(
        subset=["dte_code", "choice_code", "academic_year", "counselling_round", "seat_quota", "raw_category"],
        keep="first",
    )
    duplicates_removed = len(valid_before_dedup) - len(valid_df)

    col_df.to_csv(os.path.join(PARSED_DIR, "phase3_mahacet_colleges.csv"), index=False)
    valid_df.to_csv(os.path.join(PARSED_DIR, "phase3_mahacet_cutoffs_valid.csv"), index=False)
    rejected_df.to_csv(os.path.join(PARSED_DIR, "phase3_mahacet_cutoffs_rejected.csv"), index=False)

    breakdown = (
        valid_df.groupby(["academic_year", "counselling_round", "seat_quota"])
        .size()
        .reset_index(name="valid_unique_records")
        .to_dict("records")
    )

    val_report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "unique_dte_colleges": len(col_df),
        "raw_cutoff_rows_parsed": len(raw_df),
        "rejected_rows": len(rejected_df),
        "duplicates_removed": duplicates_removed,
        "valid_unique_records_ready_for_import": len(valid_df),
        "breakdown_by_year_round_quota": breakdown,
    }
    with open(os.path.join(DOC_DIR, "PHASE3_VALIDATION_REPORT.json"), "w") as f:
        json.dump(val_report, f, indent=2)

    print("=== PHASE 3 VALIDATION & DRY-RUN SUMMARY ===")
    print(json.dumps(val_report, indent=2))


if __name__ == "__main__":
    main()
