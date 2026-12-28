"""
Post-Deployment Smoke Test for EduPredict AI Backend.
Usage: python scripts/smoke_test.py https://your-backend.onrender.com
"""

import sys
import httpx


def main():
    base = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:8000"
    print(f"Running smoke test against {base} ...")
    with httpx.Client(timeout=20.0) as client:
        for path in ["/api/health", "/api/colleges?limit=5", "/api/analytics/overview", "/api/ml/models/metrics"]:
            r = client.get(f"{base}{path}")
            print(f"  GET {path} -> {r.status_code}")
            assert r.status_code == 200, f"Unexpected status {r.status_code} for {path}"
    print("PASS: Live smoke test succeeded.")


if __name__ == "__main__":
    main()
