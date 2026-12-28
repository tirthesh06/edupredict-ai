"""
Downloads and inspects official Maharashtra State CET Cell Engineering CAP Cutoff PDFs (2022-2024)
from http://fe2025.mahacet.org/
"""

import os
import re
import hashlib
import json
from datetime import datetime, timezone
import requests
import pandas as pd
from pypdf import PdfReader

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW_DIR = os.path.join(BASE_DIR, "data", "external", "raw", "mahacet")
PARSED_DIR = os.path.join(BASE_DIR, "data", "external", "parsed")
os.makedirs(RAW_DIR, exist_ok=True)
os.makedirs(PARSED_DIR, exist_ok=True)

HEADERS = {"User-Agent": "EduPredictAI-AcademicResearch/1.0"}

CET_PDFS = [
    (2024, "Round 1", "MH", "https://fe2025.mahacet.org/2024/2024ENGG_CAP1_CutOff.pdf"),
    (2024, "Round 1", "AI", "https://fe2025.mahacet.org/2024/2024ENGG_CAP1_AI_CutOff.pdf"),
    (2024, "Round 2", "MH", "https://fe2025.mahacet.org/2024/2024ENGG_CAP2_CutOff.pdf"),
    (2024, "Round 3", "MH", "https://fe2025.mahacet.org/2024/2024ENGG_CAP3_CutOff.pdf"),
    (2023, "Round 1", "MH", "https://fe2025.mahacet.org/2023/2023ENGG_CAP1_CutOff.pdf"),
    (2022, "Round 1", "MH", "https://fe2025.mahacet.org/2022/2022ENGG_CAP1_CutOff.pdf"),
]


def download_all():
    meta_list = []
    for year, rnd, quota, url in CET_PDFS:
        fname = os.path.basename(url)
        fpath = os.path.join(RAW_DIR, fname)
        meta = {
            "year": year, "round": rnd, "quota": quota, "url": url,
            "filename": fname, "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "http_status": None, "bytes": 0, "sha256": None, "pages": 0,
        }
        try:
            if not os.path.exists(fpath):
                r = requests.get(url, headers=HEADERS, timeout=45, verify=False)
                meta["http_status"] = r.status_code
                if r.status_code == 200 and r.content[:4] == b"%PDF":
                    with open(fpath, "wb") as f:
                        f.write(r.content)
            else:
                meta["http_status"] = 200
            if os.path.exists(fpath):
                data = open(fpath, "rb").read()
                meta["bytes"] = len(data)
                meta["sha256"] = hashlib.sha256(data).hexdigest()
                reader = PdfReader(fpath)
                meta["pages"] = len(reader.pages)
                if year == 2024 and rnd == "Round 1" and quota == "MH":
                    print("=== SAMPLE PAGE 1 OF 2024ENGG_CAP1_CutOff.pdf ===")
                    print((reader.pages[0].extract_text() or "")[:1200])
        except Exception as exc:
            meta["error"] = str(exc)[:150]
        meta_list.append(meta)
        print(f"CET {year} {rnd} ({quota}): status={meta['http_status']}, pages={meta['pages']}, bytes={meta['bytes']}")

    with open(os.path.join(PARSED_DIR, "mahacet_download_log.json"), "w") as f:
        json.dump(meta_list, f, indent=2)


if __name__ == "__main__":
    download_all()
