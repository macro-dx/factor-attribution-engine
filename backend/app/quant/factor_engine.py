from __future__ import annotations

from typing import Any, Dict, List

import numpy as np

FACTORS: List[Dict[str, Any]] = [
    {"id": "MKT", "name": "Market (MKT)", "ltm_return_bps": 1100.0, "ann_vol": 0.155},
    {"id": "QMJ", "name": "Quality (QMJ)", "ltm_return_bps": 420.0, "ann_vol": 0.068},
    {"id": "MOM", "name": "Momentum (MOM)", "ltm_return_bps": 440.0, "ann_vol": 0.095},
    {"id": "HML", "name": "Value (HML)", "ltm_return_bps": 390.0, "ann_vol": 0.088},
    {"id": "SMB", "name": "Size (SMB)", "ltm_return_bps": 210.0, "ann_vol": 0.075},
    {"id": "DUR", "name": "10Y Rate Beta (DUR)", "ltm_return_bps": 340.0, "ann_vol": 0.072},
]

# 10 Conflict-Free S&P 500 Issuers (XLP / XLI / XLB) with Factor Loadings [MKT, QMJ, MOM, HML, SMB, DUR]
SECURITIES: Dict[str, Dict[str, Any]] = {
    "WMT": {"name": "Walmart Inc.", "sector": "XLP", "betas": [0.72, 0.78, 0.58, -0.15, -0.42, 0.25], "idio_alpha_bps": 420.0, "idio_vol": 0.115},
    "COST": {"name": "Costco Wholesale", "sector": "XLP", "betas": [0.85, 0.88, 0.62, -0.45, -0.40, 0.32], "idio_alpha_bps": 280.0, "idio_vol": 0.125},
    "LIN": {"name": "Linde plc", "sector": "XLB", "betas": [0.88, 0.74, 0.28, -0.12, -0.35, 0.18], "idio_alpha_bps": 340.0, "idio_vol": 0.110},
    "PG": {"name": "Procter & Gamble", "sector": "XLP", "betas": [0.60, 0.72, 0.10, 0.05, -0.45, 0.35], "idio_alpha_bps": 160.0, "idio_vol": 0.095},
    "KO": {"name": "Coca-Cola Co.", "sector": "XLP", "betas": [0.64, 0.66, 0.12, 0.10, -0.40, 0.30], "idio_alpha_bps": 140.0, "idio_vol": 0.098},
    "CAT": {"name": "Caterpillar Inc.", "sector": "XLI", "betas": [1.22, 0.35, 0.65, 0.52, -0.10, -0.32], "idio_alpha_bps": 380.0, "idio_vol": 0.165},
    "DE": {"name": "Deere & Company", "sector": "XLI", "betas": [1.15, 0.20, -0.25, 0.48, -0.05, -0.28], "idio_alpha_bps": -180.0, "idio_vol": 0.170},
    "RTX": {"name": "RTX Corporation", "sector": "XLI", "betas": [0.95, 0.28, 0.52, 0.42, -0.15, -0.18], "idio_alpha_bps": 260.0, "idio_vol": 0.140},
    "UNP": {"name": "Union Pacific", "sector": "XLI", "betas": [1.08, 0.45, 0.20, 0.34, -0.18, -0.22], "idio_alpha_bps": 110.0, "idio_vol": 0.130},
    "VMC": {"name": "Vulcan Materials", "sector": "XLB", "betas": [1.18, 0.32, 0.44, 0.38, 0.25, -0.35], "idio_alpha_bps": 210.0, "idio_vol": 0.155},
}

BOOKS: Dict[str, Dict[str, Any]] = {
    "quality": {
        "id": "quality",
        "name": "Core Quality Book",
        "style": "Long-Only Quality & Defensive",
        "crowding_z": 0.6,
        "crowding_label": "+0.6σ (Low)",
        "crowding_cls": "tag-green",
        "weights": {"WMT": 0.25, "COST": 0.20, "LIN": 0.25, "PG": 0.15, "KO": 0.15},
    },
    "cyclical": {
        "id": "cyclical",
        "name": "Cyclical Infra Book",
        "style": "Long-Only Industrial & Infrastructure",
        "crowding_z": 1.9,
        "crowding_label": "+1.9σ (Elevated)",
        "crowding_cls": "tag-amber",
        "weights": {"CAT": 0.25, "DE": 0.20, "RTX": 0.20, "UNP": 0.20, "VMC": 0.15},
    },
    "ls": {
        "id": "ls",
        "name": "Barbell Long/Short",
        "style": "Factor-Neutral Long/Short Equity",
        "crowding_z": 0.3,
        "crowding_label": "+0.3σ (Neutral)",
        "crowding_cls": "tag-green",
        "weights": {"WMT": 0.35, "LIN": 0.35, "CAT": 0.30, "DE": -0.40, "COST": -0.35},
    },
}


def compute_book_attribution(book_id: str) -> Dict[str, Any]:
    if book_id not in BOOKS:
        raise ValueError(f"Unknown book_id '{book_id}'.")

    b = BOOKS[book_id]
    weights = b["weights"]
    n_f = len(FACTORS)

    port_betas = np.zeros(n_f, dtype=float)
    port_alpha_bps = 0.0
    idio_var = 0.0
    holdings_out: List[Dict[str, Any]] = []

    for ticker, w in weights.items():
        sec = SECURITIES[ticker]
        betas = np.array(sec["betas"], dtype=float)
        port_betas += w * betas
        port_alpha_bps += w * sec["idio_alpha_bps"]
        idio_var += (w * sec["idio_vol"]) ** 2

        sec_factor_bps = float(np.sum(betas * np.array([f["ltm_return_bps"] for f in FACTORS])))
        holdings_out.append(
            {
                "ticker": ticker,
                "name": sec["name"],
                "sector": sec["sector"],
                "weight_pct": round(w * 100.0, 1),
                "mkt_beta": round(sec["betas"][0], 2),
                "qmj_beta": round(sec["betas"][1], 2),
                "mom_beta": round(sec["betas"][2], 2),
                "dur_beta": round(sec["betas"][5], 2),
                "idio_alpha_bps": round(sec["idio_alpha_bps"], 1),
                "contrib_bps": round(w * (sec_factor_bps + sec["idio_alpha_bps"]), 1),
            }
        )

    factor_rows: List[Dict[str, Any]] = []
    factor_var = 0.0
    total_factor_bps = 0.0

    for i, f in enumerate(FACTORS):
        beta_i = float(port_betas[i])
        contrib_bps = round(beta_i * f["ltm_return_bps"], 2)
        total_factor_bps += contrib_bps
        factor_var += (beta_i * f["ann_vol"]) ** 2
        factor_rows.append(
            {
                "id": f["id"],
                "name": f["name"],
                "beta": round(beta_i, 2),
                "contrib_bps": contrib_bps,
                "is_alpha": False,
            }
        )

    port_alpha_bps = round(port_alpha_bps, 2)
    factor_rows.append(
        {
            "id": "ALPHA",
            "name": "Idiosyncratic Alpha (α)",
            "beta": None,
            "contrib_bps": port_alpha_bps,
            "is_alpha": True,
        }
    )

    total_return_bps = round(total_factor_bps + port_alpha_bps, 2)
    additivity_err_bps = round(abs(sum(r["contrib_bps"] for r in factor_rows) - total_return_bps), 4)

    total_var = max(factor_var + idio_var, 1e-9)
    factor_risk_pct = round((factor_var / total_var) * 100.0, 1)
    idio_risk_pct = round(100.0 - factor_risk_pct, 1)

    tracking_error_pct = round(float(np.sqrt(idio_var)) * 100.0, 2)
    info_ratio = round((port_alpha_bps / 100.0) / max(tracking_error_pct, 0.1), 2)

    return {
        "id": b["id"],
        "name": b["name"],
        "style": b["style"],
        "crowding_z": b["crowding_z"],
        "crowding_label": b["crowding_label"],
        "crowding_cls": b["crowding_cls"],
        "total_return_bps": total_return_bps,
        "total_return_pct": round(total_return_bps / 100.0, 2),
        "alpha_bps": port_alpha_bps,
        "additivity_err_bps": additivity_err_bps,
        "factor_risk_pct": factor_risk_pct,
        "idio_risk_pct": idio_risk_pct,
        "tracking_error_pct": tracking_error_pct,
        "info_ratio": info_ratio,
        "factors": factor_rows,
        "holdings": holdings_out,
    }


def build_attribution_universe() -> Dict[str, Any]:
    books = {k: compute_book_attribution(k) for k in BOOKS}
    return {
        "book_count": len(books),
        "data_source": "Deterministic 6-Factor OLS Return & Variance Attribution (XLP/XLI/XLB Universe)",
        "books": books,
    }
