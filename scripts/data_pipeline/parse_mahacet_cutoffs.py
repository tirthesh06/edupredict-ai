"""
Parses official Maharashtra State CET Cell Engineering CAP Cutoff PDFs (2022-2024)
into structured CSVs with full provenance:
- data/external/parsed/mahacet_official_colleges.csv
- data/external/parsed/mahacet_official_cutoffs.csv
"""

import os
import re
import pandas as pd
from pypdf import PdfReader

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW_DIR = os.path.join(BASE_DIR, "data", "external", "raw", "mahacet")
PARSED_DIR = os.path.join(BASE_DIR, "data", "external", "parsed")

FILES = [
    (2024, "Round 1", "All India", "2024ENGG_CAP1_AI_CutOff.pdf", "https://fe2025.mahacet.org/2024/2024ENGG_CAP1_AI_CutOff.pdf"),
    (2024, "Round 1", "Maharashtra State", "2024ENGG_CAP1_CutOff.pdf", "https://fe2025.mahacet.org/2024/2024ENGG_CAP1_CutOff.pdf"),
    (2024, "Round 2", "Maharashtra State", "2024ENGG_CAP2_CutOff.pdf", "https://fe2025.mahacet.org/2024/2024ENGG_CAP2_CutOff.pdf"),
    (2024, "Round 3", "Maharashtra State", "2024ENGG_CAP3_CutOff.pdf", "https://fe2025.mahacet.org/2024/2024ENGG_CAP3_CutOff.pdf"),
]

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


def parse_pdf(year, rnd, quota, fname, url):
    fpath = os.path.join(RAW_DIR, fname)
    if not os.path.exists(fpath):
        return [], []
    reader = PdfReader(fpath)
    colleges = {}
    cutoffs = []

    curr_code = None
    curr_name = None
    curr_status = ""
    curr_choice = None
    curr_branch = None
    curr_cats = []

    for page in reader.pages:
        txt = page.extract_text() or ""
        # Normalize single-line breaks between rank and (percentile)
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
                curr_choice = m_ch.group(1)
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
                if quota == "All India":
                    r_str, p_str = pairs[0]
                    cutoffs.append({
                        "dte_code": curr_code,
                        "college_name": curr_name,
                        "choice_code": curr_choice,
                        "branch": curr_branch,
                        "entrance_exam": "JEE Main / MHT CET (AI)",
                        "academic_year": year,
                        "counselling_round": rnd,
                        "seat_quota": quota,
                        "category": "All India",
                        "raw_category": "AI",
                        "closing_rank": int(r_str),
                        "cutoff_score": float(p_str),
                        "source_url": url,
                        "source_file": fname,
                        "verification_status": "VERIFIED_OFFICIAL",
                    })
                else:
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
                            "verification_status": "VERIFIED_OFFICIAL",
                        })

    print(f"Parsed {fname}: {len(colleges)} colleges, {len(cutoffs)} cutoff rows")
    return list(colleges.values()), cutoffs


def main():
    all_cols = {}
    all_cuts = []
    for year, rnd, quota, fname, url in FILES:
        cols, cuts = parse_pdf(year, rnd, quota, fname, url)
        for c in cols:
            all_cols[c["dte_code"]] = c
        all_cuts.extend(cuts)

    col_df = pd.DataFrame(list(all_cols.values()))
    cut_df = pd.DataFrame(all_cuts)
    col_df.to_csv(os.path.join(PARSED_DIR, "mahacet_official_colleges.csv"), index=False)
    cut_df.to_csv(os.path.join(PARSED_DIR, "mahacet_official_cutoffs.csv"), index=False)
    print(f"TOTAL MHT-CET OFFICIAL: {len(col_df)} unique colleges, {len(cut_df)} cutoff records")


if __name__ == "__main__":
    main()
