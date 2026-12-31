"""Production HTTP service. The API and client share an origin."""
import json
import math
import os
import re
import sqlite3
from contextlib import closing
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field, ConfigDict
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

ROOT = Path(__file__).resolve().parent
DB = Path(os.environ.get("APP_DB", ROOT / "application.sqlite3"))
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


@app.exception_handler(RequestValidationError)
async def invalid_payload(request, error):
    # Framework validation details can include a complete copy of the input.
    return JSONResponse({"detail": "Invalid request body"}, status_code=422)


def connect():
    return sqlite3.connect(DB, timeout=10)


@app.get("/")
def home():
    return FileResponse(ROOT / "client/index.html")


@app.get("/app.js")
def script():
    return FileResponse(ROOT / "client/app.js")


with closing(connect()) as db, db:
    db.execute("CREATE TABLE IF NOT EXISTS activity (day TEXT PRIMARY KEY, completed INTEGER NOT NULL)")


@app.get("/api/health")
def health():
    with closing(connect()) as db:
        db.execute("SELECT day FROM activity LIMIT 1").fetchone()
    return {"status": "ok", "database": "connected"}


def record():
    # Only a daily total is retained. Never store a message, sketch, feature vector or prediction.
    with closing(connect()) as db, db:
        db.execute("""INSERT INTO activity VALUES (date('now'), 1)
                   ON CONFLICT(day) DO UPDATE SET completed = completed + 1""")
        db.execute("DELETE FROM activity WHERE day < date('now', '-30 days')")


from classifier import score


class Request(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)
    message: str = Field(min_length=1, max_length=4000)


@app.post("/api/predict")
def predict(data: Request):
    value = score(data.message)
    if value is None:
        raise HTTPException(422, "No supported English words. No safety assessment was made.")
    record()
    return {"score":value}
