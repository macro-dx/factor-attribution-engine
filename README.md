# Factor Attribution & Alpha Decomposition

Deterministic 6-factor OLS return and variance attribution workbench separating idiosyncratic stock-selection alpha from Market, Quality, Momentum, Value, Size, and 10Y Rate betas across conflict-free `XLP`/`XLI`/`XLB` equity books (`Core Quality`, `Cyclical Infra`, and `Barbell Long/Short`).

## Quick Start

```bash
uv venv .venv
source .venv/bin/activate
uv pip install -r requirements.txt
python backend/scripts/generate_snapshots.py
python backend/evals/run_evals.py
pytest -q
uvicorn app.main:app --app-dir backend --reload --port 8000
```
