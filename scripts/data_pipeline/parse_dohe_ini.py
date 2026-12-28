"""
Parses the official 37-page Ministry of Education / DoHE Institutions of National Importance PDF
(data/external/raw/dohe_institutions_of_national_importance.pdf) into structured CSV records.
"""

import os
import re
import pandas as pd
from pypdf import PdfReader

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PDF_PATH = os.path.join(BASE_DIR, "data", "external", "raw", "dohe_institutions_of_national_importance.pdf")
OUT_CSV = os.path.join(BASE_DIR, "data", "external", "parsed", "dohe_ini_official.csv")

INDIAN_STATES = [
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Delhi", "Goa",
    "Gujarat", "Haryana", "Himachal Pradesh", "Jammu and Kashmir", "Jharkhand", "Karnataka",
    "Kerala", "Ladakh", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram",
    "Nagaland", "Odisha", "Puducherry", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu",
    "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal", "Chandigarh",
    "Andaman and Nicobar Islands", "Dadra and Nagar Haveli", "Daman and Diu", "Lakshadweep"
]

SOURCE_URL = "https://www.dohe-education.gov.in/static/uploads/2026/01/9de3a363f1e3ca10e9645b323f76738e.pdf"


def parse_ini_pdf():
    reader = PdfReader(PDF_PATH)
    full_lines = []
    for page in reader.pages:
        txt = page.extract_text() or ""
        for line in txt.splitlines():
            s = line.strip()
            if s and s not in ("Institutions of National Importance", "S.", "No.", "Name of", "Institute", "City", "State/U", "T", "Name of", "Act", "Administrativ", "e", "Ministry/Depa", "rtment"):
                full_lines.append(s)

    joined = " ".join(full_lines)
    # Normalize whitespace
    joined = re.sub(r"\s+", " ", joined)

    # Split by entry numbers " 1 ", " 2 ", ... " 170 "
    # Find all occurrences of standalone integers 1..250 followed by a Capitalized institute name
    pattern = re.compile(r"(?:^|\s)(\d{1,3})\s+([A-Z][A-Za-z0-9,\-\.\(\)&/'\s]{6,180}?)(?=\s+\d{1,3}\s+[A-Z]|$)")
    rows = []
    seen_nums = set()

    # Better: split text at each sequential S.No. 1, 2, 3...
    tokens = joined.split(" ")
    blocks = []
    curr = []
    expected = 1
    for tok in tokens:
        if tok.isdigit() and int(tok) == expected:
            if curr:
                blocks.append((expected - 1, " ".join(curr)))
            curr = []
            expected += 1
        else:
            curr.append(tok)
    if curr:
        blocks.append((expected - 1, " ".join(curr)))

    for sno, block in blocks:
        if sno < 1:
            continue
        # Find state in block
        matched_state = None
        state_idx = -1
        for st in sorted(INDIAN_STATES, key=len, reverse=True):
            # Handle line-wrapped state names like "Uttar Pradesh" or "Madhya Pradesh"
            idx = block.find(st)
            if idx != -1:
                matched_state = st
                state_idx = idx
                break

        if not matched_state:
            continue

        before_state = block[:state_idx].strip()
        # Usually before_state ends with City (1-2 words), preceded by Institute Name
        # Clean common wrapped words
        before_state = re.sub(r"\s+", " ", before_state)
        parts = before_state.rsplit(" ", 1)
        inst_name = parts[0].strip() if len(parts) == 2 else before_state
        city = parts[1].strip() if len(parts) == 2 else ""

        # Infer exam relevance from institute name
        low = inst_name.lower()
        if "indian institute of technology" in low and "information" not in low:
            exam = "JEE Advanced"
        elif "national institute of technology" in low or "information technology" in low or "school of planning" in low:
            exam = "JEE Main"
        elif "all india institute of medical sciences" in low or "jawaharlal institute of postgraduate medical" in low:
            exam = "NEET"
        elif "university" in low:
            exam = "CUET"
        else:
            exam = "National / Institute-Specific"

        rows.append({
            "serial_no": sno,
            "institution_name": inst_name,
            "city": city,
            "state": matched_state,
            "institution_type": "Institution of National Importance (INI)",
            "entrance_exam": exam,
            "source_name": "Department of Higher Education, Ministry of Education",
            "source_url": SOURCE_URL,
            "source_file": "dohe_institutions_of_national_importance.pdf",
            "academic_year": 2025,
            "verification_status": "VERIFIED_OFFICIAL",
        })

    df = pd.DataFrame(rows)
    df.to_csv(OUT_CSV, index=False)
    print(f"Parsed {len(df)} official INI institutions -> {OUT_CSV}")
    return df


if __name__ == "__main__":
    df = parse_ini_pdf()
    print(df[["serial_no", "institution_name", "city", "state", "entrance_exam"]].head(12).to_string(index=False))
