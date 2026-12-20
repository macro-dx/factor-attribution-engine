from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import app
from evals.run_evals import run_eval_suite


def test_eight_case_attribution_evals():
    summary = run_eval_suite()
    assert summary["total"] == 8
    assert summary["passed"] == 8
    assert summary["pass_rate_pct"] == 100.0


def test_api_books_and_universe():
    client = TestClient(app)
    assert client.get("/api/health").status_code == 200
    r = client.get("/api/universe")
    assert r.status_code == 200
    assert r.json()["book_count"] == 3

    r_ls = client.get("/api/books/ls")
    assert r_ls.status_code == 200
    assert r_ls.json()["additivity_err_bps"] < 0.01
