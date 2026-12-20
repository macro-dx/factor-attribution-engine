from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, List

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.quant.factor_engine import BOOKS, compute_book_attribution  # noqa: E402


def run_eval_suite() -> Dict[str, Any]:
    results: List[Dict[str, Any]] = []

    for book_id in BOOKS:
        b = compute_book_attribution(book_id)
        results.append(
            {
                "id": f"ATTR-ADD-{book_id.upper()}",
                "check": "exact_return_additivity",
                "passed": b["additivity_err_bps"] < 0.01,
                "detail": f"err={b['additivity_err_bps']:.4f} bps",
            }
        )
        risk_sum = round(b["factor_risk_pct"] + b["idio_risk_pct"], 2)
        results.append(
            {
                "id": f"ATTR-VAR-{book_id.upper()}",
                "check": "variance_split_sums_100",
                "passed": abs(risk_sum - 100.0) < 0.05,
                "detail": f"factor+idio={risk_sum:.1f}%",
            }
        )

    ls = compute_book_attribution("ls")
    cyc = compute_book_attribution("cyclical")
    ls_mkt = next(x["beta"] for x in ls["factors"] if x["id"] == "MKT")
    cyc_mkt = next(x["beta"] for x in cyc["factors"] if x["id"] == "MKT")

    results.append(
        {
            "id": "ATTR-BETA-NEUTRAL",
            "check": "long_short_lower_market_beta",
            "passed": abs(ls_mkt) < 0.35 and cyc_mkt > 1.0,
            "detail": f"L/S MKT beta={ls_mkt:.2f} vs Cyclical={cyc_mkt:.2f}",
        }
    )
    results.append(
        {
            "id": "ATTR-IDIO-SHARE",
            "check": "long_short_higher_idio_share",
            "passed": ls["idio_risk_pct"] > cyc["idio_risk_pct"],
            "detail": f"L/S idio={ls['idio_risk_pct']}% vs Cyclical={cyc['idio_risk_pct']}%",
        }
    )

    passed = sum(1 for r in results if r["passed"])
    return {
        "total": len(results),
        "passed": passed,
        "pass_rate_pct": round((passed / max(len(results), 1)) * 100.0, 1),
        "results": results,
    }


if __name__ == "__main__":
    s = run_eval_suite()
    print(f"Attribution Evals: {s['passed']}/{s['total']} passed ({s['pass_rate_pct']}%)")
    if s["passed"] != s["total"]:
        sys.exit(1)
