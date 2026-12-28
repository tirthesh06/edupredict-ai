import os
import json
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAW_DIR = os.path.join(BASE_DIR, "data", "external", "raw")
EXT_DIR = os.path.join(BASE_DIR, "data", "external")

TARGETS = [
    ("mahacet", "https://cetcell.mahacet.org/"),
    ("ugc", "https://www.ugc.gov.in/"),
    ("nta", "https://nta.ac.in/"),
]

HEADERS = {
    "User-Agent": "EduPredictAI-AcademicResearch/1.0"
}

found = {}
for key, url in TARGETS:
    r = requests.get(url, headers=HEADERS, timeout=20)
    with open(os.path.join(RAW_DIR, f"{key}_home.html"), "wb") as f:
        f.write(r.content)
    soup = BeautifulSoup(r.text, "lxml")
    links = []
    for a in soup.find_all("a", href=True):
        href = urljoin(url, a["href"])
        txt = a.get_text(" ", strip=True)
        low = (href + " " + txt).lower()
        if any(k in low for k in ["cutoff", "cap", "merit", "university", "college", "list", ".pdf", ".xlsx", ".csv", "aishe", "nirf", "engineering", "medical", "cuet", "jee", "neet"]):
            links.append({"text": txt[:100], "href": href})
    found[key] = links[:60]
    print(f"{key}: total relevant links found = {len(links)}")

with open(os.path.join(EXT_DIR, "discovered_links.json"), "w", encoding="utf-8") as f:
    json.dump(found, f, indent=2)
