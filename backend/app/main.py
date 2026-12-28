import logging
import os
import sys
import time
from collections import defaultdict

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("edupredict.api")

# Ensure D: drive py_packages is on sys.path if installed there
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PY_PKG_DIR = os.path.join(BASE_DIR, "py_packages")
if os.path.isdir(PY_PKG_DIR) and PY_PKG_DIR not in sys.path:
    sys.path.insert(0, PY_PKG_DIR)

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from app.database.config import engine
from app.database.seed import init_and_seed
from app.api import auth, students, colleges, predictions, analytics, ml_routes, spark_routes, reports

# Simple in-memory rate limiter for auth endpoints
_auth_hits = defaultdict(list)
AUTH_RATE_LIMIT = 40  # max requests per minute per IP


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_and_seed()
    yield


app = FastAPI(
    title="EduPredict AI API",
    description="Distributed Admission Consulting Analytics Platform for Indian Students Using Apache Spark & Machine Learning",
    version="1.0.0",
    lifespan=lifespan,
)

cors_origins = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000",
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in cors_origins if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def security_and_rate_limit_middleware(request: Request, call_next):
    if request.url.path.startswith("/api/auth/"):
        ip = request.client.host if request.client else "unknown"
        now = time.time()
        _auth_hits[ip] = [t for t in _auth_hits[ip] if now - t < 60]
        if len(_auth_hits[ip]) >= AUTH_RATE_LIMIT:
            return JSONResponse(status_code=429, content={"detail": "Too many authentication requests. Please wait a minute."})
        _auth_hits[ip].append(now)

    response: Response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


app.include_router(auth.router)
app.include_router(students.router)
app.include_router(colleges.router)
app.include_router(predictions.router)
app.include_router(analytics.router)
app.include_router(ml_routes.router)
app.include_router(spark_routes.router)
app.include_router(reports.router)


@app.get("/api/health")
def health_check():
    db_ok = True
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception:
        db_ok = False
    return {
        "status": "healthy" if db_ok else "degraded",
        "database_connected": db_ok,
        "service": "EduPredict AI Backend",
        "version": "1.0.0",
    }
