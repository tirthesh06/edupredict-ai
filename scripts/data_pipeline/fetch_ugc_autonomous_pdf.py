"""
Parses the official UGC List of 1,877 Approved Autonomous Colleges (as on 30.06.2026):
https://www.ugc.gov.in/pdfnews/8688705_List-of-Autonomous-Colleges.pdf
"""

import os
import re
import hashlib
import pandas as pd
from pypdf import PdfReader

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW_DIR = os.path.join(BASE_DIR, "data", "external", "raw")
PARSED_DIR = os.path.join(BASE_DIR, "data", "external", "parsed")
PDF_URL = "https://www.ugc.gov.in/pdfnews/8688705_List-of-Autonomous-Colleges.pdf"
PDF_PATH = os.path.join(RAW_DIR, "ugc_autonomous_colleges.pdf")
OUT_CSV = os.path.join(PARSED_DIR, "ugc_autonomous_colleges_official.csv")


def parse_ugc_pdf():
    with open(PDF_PATH, "rb") as f:
        sha = hashlib.sha256(f.read()).hexdigest()

    reader = PdfReader(PDF_PATH)
    rows = []
    current_state = "India"
    current_uni = ""

    # Combine lines across pages 6..end
    all_lines = []
    for p_idx in range(6, len(reader.pages)):
        txt = reader.pages[p_idx].extract_text() or ""
        for line in txt.splitlines():
            s = re.sub(r"\s+", " ", line).strip()
            if s:
                all_lines.append(s)

    # Merge multi-line entries before parsing
    merged = []
    for s in all_lines:
        if s.startswith("Page ") or s.startswith("LIST OF AUTONOMOUS") or s.startswith("S.NO.") or s.startswith("FOR THE FIRST") or s.startswith("PERIOD OF"):
            continue
        if s.startswith("STATE:") or s.startswith("AFFILIATING UNIVERSITY:") or re.match(r"^\d{1,4}\.\s+", s):
            merged.append(s)
        elif merged:
            merged[-1] += " " + s

    for s in merged:
        if s.startswith("STATE:"):
            current_state = s.replace("STATE:", "").strip().title()
            continue
        if s.startswith("AFFILIATING UNIVERSITY:"):
            current_uni = s.replace("AFFILIATING UNIVERSITY:", "").strip().rstrip(".")
            continue

        m = re.match(r"^(\d{1,4})\.\s+(.+)$", s)
        if not m:
            continue
        sno = int(m.group(1))
        rest = m.group(2).strip()

        # Strip trailing conferment year & validity period e.g. "2025-2026 2025-2026 to 2029-2030"
        rest_clean = re.sub(r"\s+\d{4}-\d{4}\s+\d{4}-\d{4}\s+to\s+\d{4}-\d{4}.*$", "", rest).strip()
        rest_clean = re.sub(r"\s+\d{4}-\d{4}$", "", rest_clean).strip()

        # Extract city/district from comma-separated parts if present
        parts = [p.strip() for p in rest_clean.split(",")]
        college_name = parts[0] if parts else rest_clean
        city = "India"
        if len(parts) >= 2:
            # Last part often has "City -522102"
            city_raw = re.sub(r"[-–]\s*\d{6}.*$", "", parts[-1]).strip()
            if city_raw and len(city_raw) <= 40:
                city = city_raw

        rows.append({
            "serial_no": sno,
            "institution_name": rest_clean[:195],
            "short_name": college_name[:180],
            "city": city,
            "state": current_state,
            "affiliating_university": current_uni[:180],
            "institution_type": "UGC Autonomous College",
            "source_name": "University Grants Commission (UGC)",
            "source_url": PDF_URL,
            "source_file": "ugc_autonomous_colleges.pdf",
            "sha256": sha,
            "academic_year": 2026,
            "verification_status": "OFFICIAL_BUT_PARTIAL",
        })

    df = pd.DataFrame(rows).drop_duplicates(subset=["institution_name", "state"])
    df.to_csv(OUT_CSV, index=False)
    print(f"Parsed {len(df)} unique official UGC Autonomous Colleges across {df['state'].nunique()} states -> {OUT_CSV}")
    return df


if __name__ == "__main__":
    df = parse_ugc_pdf()
    print(df[["short_name", "city", "state"]].head(10).to_string(index=False))
