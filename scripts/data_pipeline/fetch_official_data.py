"""
Phase 2 & 3: Official Data Source Probe & Bulk Downloader (Ethical, Public-Only).
- Never bypasses CAPTCHAs, login walls, or anti-bot protections.
- Records HTTP status, SHA-256 checksum, retrieval timestamp, and availability for every source.
- Downloads publicly accessible NIRF official ranking tables (2021-2024) and parses real institution records.
"""

import os
import json
import hashlib
from datetime import datetime, timezone
import requests
from bs4 import BeautifulSoup
import pandas as pd

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
EXT_DIR = os.path.join(BASE_DIR, "data", "external")
RAW_DIR = os.path.join(EXT_DIR, "raw")
PARSED_DIR = os.path.join(EXT_DIR, "parsed")
os.makedirs(RAW_DIR, exist_ok=True)
os.makedirs(PARSED_DIR, exist_ok=True)

HEADERS = {
    "User-Agent": "EduPredictAI-AcademicResearch/1.0 (+https://github.com/edupredict-ai; academic-research)"
}

PORTALS_TO_PROBE = [
    ("NIRF Official Portal", "https://www.nirfindia.org/"),
    ("AISHE Dashboard", "https://dashboard.aishe.gov.in/"),
    ("AICTE India", "https://www.aicte-india.org/"),
    ("UGC India", "https://www.ugc.gov.in/"),
    ("JoSAA Portal", "https://josaa.nic.in/"),
    ("JoSAA Admissions", "https://josaa.admissions.nic.in/"),
    ("Maharashtra CET Cell", "https://cetcell.mahacet.org/"),
    ("MCC Medical Counselling", "https://mcc.nic.in/"),
    ("NTA Official", "https://nta.ac.in/"),
    ("NTA CUET UG", "https://exams.nta.ac.in/CUET-UG/"),
    ("data.gov.in OGD", "https://data.gov.in/"),
]

NIRF_TARGETS = [
    (2024, "Engineering", "https://www.nirfindia.org/Rankings/2024/EngineeringRanking.html"),
    (2024, "Medical", "https://www.nirfindia.org/Rankings/2024/MedicalRanking.html"),
    (2024, "University", "https://www.nirfindia.org/Rankings/2024/UniversityRanking.html"),
    (2024, "College", "https://www.nirfindia.org/Rankings/2024/CollegeRanking.html"),
    (2024, "Overall", "https://www.nirfindia.org/Rankings/2024/OverallRanking.html"),
    (2023, "Engineering", "https://www.nirfindia.org/Rankings/2023/EngineeringRanking.html"),
    (2023, "Medical", "https://www.nirfindia.org/Rankings/2023/MedicalRanking.html"),
    (2023, "University", "https://www.nirfindia.org/Rankings/2023/UniversityRanking.html"),
    (2022, "Engineering", "https://www.nirfindia.org/2022/EngineeringRanking.html"),
    (2022, "Medical", "https://www.nirfindia.org/2022/MedicalRanking.html"),
    (2021, "Engineering", "https://www.nirfindia.org/2021/EngineeringRanking.html"),
]


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def probe_portals():
    results = []
    for name, url in PORTALS_TO_PROBE:
        rec = {
            "source_name": name,
            "url": url,
            "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "http_status": None,
            "accessible": False,
            "notes": "",
        }
        try:
            r = requests.get(url, headers=HEADERS, timeout=15, allow_redirects=True)
            rec["http_status"] = r.status_code
            rec["final_url"] = r.url
            text_low = r.text[:4000].lower()
            if r.status_code == 200:
                if "captcha" in text_low or "cloudflare" in text_low:
                    rec["notes"] = "HTTP 200 but gated by anti-bot/CAPTCHA"
                elif "josaa" in url or "mcc" in url:
                    rec["accessible"] = True
                    rec["notes"] = "HTTP 200; ASP.NET interactive/CAPTCHA-gated cutoff portal (requires manual browser interaction for seat/cutoff queries)"
                elif "aishe" in url:
                    rec["accessible"] = True
                    rec["notes"] = "HTTP 200; Angular SPA dashboard (no direct static CSV dump at root URL)"
                else:
                    rec["accessible"] = True
                    rec["notes"] = f"HTTP 200 OK ({len(r.content)} bytes)"
            else:
                rec["notes"] = f"HTTP {r.status_code}"
        except Exception as exc:
            rec["notes"] = f"Request failed: {str(exc)[:180]}"
        results.append(rec)
        print(f"Probe {name}: status={rec['http_status']} | {rec['notes']}")
    return results


def download_and_parse_nirf():
    downloads = []
    all_rows = []

    for year, category, url in NIRF_TARGETS:
        fname = f"nirf_{year}_{category.lower()}.html"
        fpath = os.path.join(RAW_DIR, fname)
        dl_meta = {
            "year": year,
            "category": category,
            "url": url,
            "filename": fname,
            "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "http_status": None,
            "sha256": None,
            "rows_parsed": 0,
        }
        try:
            r = requests.get(url, headers=HEADERS, timeout=20)
            dl_meta["http_status"] = r.status_code
            if r.status_code == 200 and "<table" in r.text.lower():
                with open(fpath, "wb") as f:
                    f.write(r.content)
                dl_meta["sha256"] = sha256_bytes(r.content)

                soup = BeautifulSoup(r.text, "lxml")
                table = soup.find("table", {"id": "tbl_overall"}) or soup.find("table")
                if table:
                    tbody = table.find("tbody") or table
                    for tr in tbody.find_all("tr"):
                        tds = [td.get_text(" ", strip=True) for td in tr.find_all("td")]
                        if len(tds) >= 5 and tds[0].startswith("IR-"):
                            # NIRF format: Institute ID | Name | City | State | Score | Rank
                            inst_id = tds[0]
                            # Clean nested "More Details | ..." text from name cell if present
                            name_raw = tds[1].split("More Details")[0].strip()
                            city = tds[2]
                            state = tds[3]
                            score_val = None
                            rank_val = None
                            try:
                                score_val = float(tds[4])
                            except Exception:
                                pass
                            try:
                                rank_val = int(tds[5]) if len(tds) >= 6 else None
                            except Exception:
                                pass
                            if rank_val is not None:
                                all_rows.append({
                                    "nirf_institute_id": inst_id,
                                    "institution_name": name_raw,
                                    "city": city,
                                    "state": state,
                                    "nirf_category": category,
                                    "academic_year": year,
                                    "nirf_score": score_val,
                                    "nirf_rank": rank_val,
                                    "source_url": url,
                                    "source_file": fname,
                                    "verification_status": "VERIFIED_OFFICIAL",
                                })
                                dl_meta["rows_parsed"] += 1
        except Exception as exc:
            dl_meta["error"] = str(exc)[:180]

        downloads.append(dl_meta)
        print(f"NIRF {year} {category}: status={dl_meta['http_status']}, parsed={dl_meta['rows_parsed']}")

    if all_rows:
        df = pd.DataFrame(all_rows)
        df.to_csv(os.path.join(PARSED_DIR, "nirf_official_rankings.csv"), index=False)
        print(f"Saved {len(df)} total NIRF official ranking rows -> data/external/parsed/nirf_official_rankings.csv")
    return downloads, all_rows


if __name__ == "__main__":
    probes = probe_portals()
    downloads, rows = download_and_parse_nirf()
    manifest = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "portals_probed": probes,
        "nirf_downloads": downloads,
        "total_nirf_rows_parsed": len(rows),
    }
    with open(os.path.join(EXT_DIR, "source_register.json"), "w") as f:
        json.dump(manifest, f, indent=2)
