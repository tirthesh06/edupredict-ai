import re
import requests

HEADERS = {"User-Agent": "EduPredictAI-AcademicResearch/1.0"}
for name, u in [
    ("DTE-Page", "https://dte.maharashtra.gov.in/wp-json/wp/v2/pages/14407"),
    ("CET-Search", "https://cetcell.mahacet.org/wp-json/wp/v2/pages/19721"),
    ("CET-CAP25", "https://cetcell.mahacet.org/wp-json/wp/v2/pages/24379"),
]:
    try:
        j = requests.get(u, headers=HEADERS, timeout=20, verify=False).json()
        html = j.get("content", {}).get("rendered", "")
        urls = list(dict.fromkeys(re.findall(r"https?://[^\s'\"<>]+", html)))
        print(f"=== {name} ({len(urls)} URLs) ===")
        for x in urls[:25]:
            print(" ", x)
    except Exception as e:
        print(name, "ERR:", str(e)[:120])
