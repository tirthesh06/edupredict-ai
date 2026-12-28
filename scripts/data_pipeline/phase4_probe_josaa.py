"""
Phase 4: Ethical Probe of Official JoSAA & CSAB Portals.
- Inspects josaa.nic.in, josaa.admissions.nic.in, and csab.nic.in.
- Discovers OR-CR (Opening/Closing Rank) links, archive URLs, and downloadable PDFs/CSVs.
- Never bypasses CAPTCHAs or ASP.NET session/anti-bot controls.
"""

import os
import json
from datetime import datetime, timezone
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
EXT_DIR = os.path.join(BASE_DIR, "data", "external", "josaa")
os.makedirs(EXT_DIR, exist_ok=True)

HEADERS = {"User-Agent": "EduPredictAI-AcademicResearch/1.0"}

PORTALS = [
    ("JoSAA Main", "https://josaa.nic.in/"),
    ("JoSAA Admissions", "https://josaa.admissions.nic.in/"),
    ("JoSAA OR-CR Archive", "https://josaa.admissions.nic.in/applicant/seatmatrix/openingclosingrankarchieve.aspx"),
    ("JoSAA OR-CR Live", "https://josaa.admissions.nic.in/applicant/Result/OpeningClosingRank.aspx"),
    ("CSAB Official", "https://csab.nic.in/"),
]


def probe():
    report = {"probed_at": datetime.now(timezone.utc).isoformat(), "portals": []}
    for name, url in PORTALS:
        entry = {"name": name, "url": url, "http_status": None, "links_found": [], "access_notes": ""}
        try:
            r = requests.get(url, headers=HEADERS, timeout=20, allow_redirects=True)
            entry["http_status"] = r.status_code
            entry["final_url"] = r.url
            entry["bytes"] = len(r.content)
            low = r.text.lower()
            if "captcha" in low or "__viewstate" in low:
                entry["access_notes"] = "ASP.NET WebForms (__VIEWSTATE) / interactive postback or CAPTCHA-gated"
            elif r.status_code == 200:
                entry["access_notes"] = "HTTP 200 OK"
            else:
                entry["access_notes"] = f"HTTP {r.status_code}"

            soup = BeautifulSoup(r.text, "lxml")
            for a in soup.find_all("a", href=True):
                t = a.get_text(" ", strip=True)
                h = urljoin(r.url, a["href"])
                if any(k in (t + " " + h).lower() for k in ["opening", "closing", "rank", "archive", "archieve", "cutoff", "seat matrix", ".pdf", ".xlsx", ".csv"]):
                    entry["links_found"].append({"text": t[:90], "href": h})
            entry["links_found"] = entry["links_found"][:25]
        except Exception as exc:
            entry["access_notes"] = f"Error: {str(exc)[:180]}"
        report["portals"].append(entry)
        print(f"{name}: status={entry['http_status']} | notes={entry['access_notes']} | links={len(entry['links_found'])}")

    with open(os.path.join(EXT_DIR, "josaa_probe_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)


if __name__ == "__main__":
    probe()
