from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.quant.factor_engine import BOOKS, build_attribution_universe, compute_book_attribution
from evals.run_evals import run_eval_suite

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SNAPSHOT_PATH = PROJECT_ROOT / "frontend" / "data" / "universe.json"
FRONTEND_DIR = PROJECT_ROOT / "frontend"

app = FastAPI(title="Factor Attribution & Alpha Decomposition", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> Dict[str, str]:
    return {"status": "ok", "service": "factor-attribution-engine"}


@app.get("/api/universe")
def get_universe() -> Dict[str, Any]:
    if SNAPSHOT_PATH.exists():
        return json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))
    out = build_attribution_universe()
    out["evals"] = run_eval_suite()
    return out


@app.get("/api/books/{book_id}")
def get_book(book_id: str) -> Dict[str, Any]:
    if book_id not in BOOKS:
        raise HTTPException(status_code=404, detail=f"Book '{book_id}' not found.")
    return compute_book_attribution(book_id)


if FRONTEND_DIR.exists():
    app.mount("/", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")
