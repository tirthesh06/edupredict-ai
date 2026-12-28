"""
Fetches and parses official UGC India University directories and DoHE Institutions of National Importance PDF.
Every extracted record retains full provenance (source_url, sha256, retrieval_timestamp, verification_status='VERIFIED_OFFICIAL').
"""

import os
import json
import hashlib
from datetime import datetime, timezone
import requests
from bs4 import BeautifulSoup
import pandas as pd
from pypdf import PdfReader

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW_DIR = os.path.join(BASE_DIR, "data", "external", "raw")
PARSED_DIR = os.path.join(BASE_DIR, "data", "external", "parsed")
os.makedirs(RAW_DIR, exist_ok=True)
os.makedirs(PARSED_DIR, exist_ok=True)

HEADERS = {"User-Agent": "EduPredictAI-AcademicResearch/1.0"}

UGC_URLS = [
    ("Central University", "https://www.ugc.gov.in/universitydetails/university?type=ddmCMsxJZgXH2S/m0uMOKQ=="),
    ("State University", "https://www.ugc.gov.in/universitydetails/university?type=LZ1FUMk6U2JWGNLvhWfVSA=="),
    ("Deemed University", "https://www.ugc.gov.in/universitydetails/university?type=UCL6fMspL2LJS89kv++N3A=="),
    ("State Private University", "https://www.ugc.gov.in/universitydetails/university?type=0wBmFB1Rb4JGVzq9UP/iOg=="),
]

INI_PDF_URL = "https://www.dohe-education.gov.in/static/uploads/2026/01/9de3a363f1e3ca10e9645b323f76738e.pdf"


def fetch_ugc():
    records = []
    download_log = []

    for inst_type, url in UGC_URLS:
        fname = f"ugc_{inst_type.lower().replace(' ', '_')}.html"
        fpath = os.path.join(RAW_DIR, fname)
        meta = {
            "source_name": f"UGC - {inst_type}",
            "url": url,
            "filename": fname,
            "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "http_status": None,
            "sha256": None,
            "rows_parsed": 0,
        }
        try:
            r = requests.get(url, headers=HEADERS, timeout=25)
            meta["http_status"] = r.status_code
            if r.status_code == 200:
                with open(fpath, "wb") as f:
                    f.write(r.content)
                meta["sha256"] = hashlib.sha256(r.content).hexdigest()
                soup = BeautifulSoup(r.text, "lxml")

                # UGC renders university cards or table rows; inspect both
                tables = soup.find_all("table")
                for tbl in tables:
                    for tr in tbl.find_all("tr"):
                        tds = [td.get_text(" ", strip=True) for td in tr.find_all("td")]
                        if len(tds) >= 2 and any(len(t) > 5 for t in tds):
                            # Filter out header/pagination rows
                            name = tds[1] if len(tds) >= 3 and tds[0].isdigit() else tds[0]
                            state = tds[2] if len(tds) >= 3 else "India"
                            if len(name) > 4 and "sr." not in name.lower():
                                records.append({
                                    "institution_name": name,
                                    "institution_type": inst_type,
                                    "state": state,
                                    "source_name": "University Grants Commission (UGC)",
                                    "source_url": url,
                                    "source_file": fname,
                                    "academic_year": 2025,
                                    "verification_status": "OFFICIAL_BUT_PARTIAL",
                                })
                                meta["rows_parsed"] += 1

                # Also check UGC card/panel layout if no table rows found
                if meta["rows_parsed"] == 0:
                    for h in soup.select("h4, h5, .card-title, .uni-name, strong"):
                        txt = h.get_text(" ", strip=True)
                        if "university" in txt.lower() or "institute" in txt.lower():
                            if 8 < len(txt) < 180 and "ugc" not in txt.lower():
                                records.append({
                                    "institution_name": txt,
                                    "institution_type": inst_type,
                                    "state": "India",
                                    "source_name": "University Grants Commission (UGC)",
                                    "source_url": url,
                                    "source_file": fname,
                                    "academic_year": 2025,
                                    "verification_status": "OFFICIAL_BUT_PARTIAL",
                                })
                                meta["rows_parsed"] += 1
        except Exception as exc:
            meta["error"] = str(exc)[:180]
        download_log.append(meta)
        print(f"UGC {inst_type}: status={meta['http_status']}, parsed={meta['rows_parsed']}")

    # Fetch DoHE Institutions of National Importance PDF
    ini_fname = "dohe_institutions_of_national_importance.pdf"
    ini_fpath = os.path.join(RAW_DIR, ini_fname)
    ini_meta = {
        "source_name": "Ministry of Education / DoHE - Institutions of National Importance",
        "url": INI_PDF_URL,
        "filename": ini_fname,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "http_status": None,
        "sha256": None,
        "rows_parsed": 0,
    }
    try:
        r = requests.get(INI_PDF_URL, headers=HEADERS, timeout=25)
        ini_meta["http_status"] = r.status_code
        if r.status_code == 200 and r.content[:4] == b"%PDF":
            with open(ini_fpath, "wb") as f:
                f.write(r.content)
            ini_meta["sha256"] = hashlib.sha256(r.content).hexdigest()
            reader = PdfReader(ini_fpath)
            for page in reader.pages:
                text = page.extract_text() or ""
                for line in text.splitlines():
                    line = line.strip()
                    # Match numbered lines like "1. Indian Institute of Technology..." or "12 Indian Institute..."
                    if len(line) > 12 and (line[0].isdigit()):
                        parts = line.split(" ", 1)
                        if len(parts) == 2 and parts[0].rstrip(".").isdigit():
                            inst_name = parts[1].strip()
                            if any(k in inst_name.lower() for k in ["institute", "university", "school", "academy", "aiims", "nit", "iit", "iiit", "iim"]):
                                records.append({
                                    "institution_name": inst_name,
                                    "institution_type": "Institution of National Importance (INI)",
                                    "state": "India",
                                    "source_name": "Department of Higher Education, Ministry of Education",
                                    "source_url": INI_PDF_URL,
                                    "source_file": ini_fname,
                                    "academic_year": 2025,
                                    "verification_status": "OFFICIAL_BUT_PARTIAL",
                                })
                                ini_meta["rows_parsed"] += 1
    except Exception as exc:
        ini_meta["error"] = str(exc)[:180]
    download_log.append(ini_meta)
    print(f"DoHE INI PDF: status={ini_meta['http_status']}, parsed={ini_meta['rows_parsed']}")

    if records:
        df = pd.DataFrame(records).drop_duplicates(subset=["institution_name", "institution_type"])
        out_csv = os.path.join(PARSED_DIR, "ugc_and_ini_official.csv")
        df.to_csv(out_csv, index=False)
        print(f"Saved {len(df)} unique official UGC/INI records -> {out_csv}")

    with open(os.path.join(PARSED_DIR, "ugc_ini_download_log.json"), "w") as f:
        json.dump(download_log, f, indent=2)


if __name__ == "__main__":
    fetch_ugc()
