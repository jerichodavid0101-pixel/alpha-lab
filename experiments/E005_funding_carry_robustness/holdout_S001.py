"""One-time holdout look for frozen survivor S001 (rules in SURVIVORS.md). Do not re-run."""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402
import lab.evaluate as _e  # noqa: E402
_e.TRADING_DAYS = 365
import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location("e005run", Path(__file__).resolve().parent / "run.py")
_m = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_m)
sim_pair = _m.sim_pair


def load_full(c):
    s = data.binance_monthly("spot_1d", c, "2020-01", end_excl="2026-12")["close"]
    p = data.binance_monthly("perp_1d", c, "2020-01", end_excl="2026-12")["close"]
    f = data.binance_monthly("funding", c, "2020-01", end_excl="2026-12")["last_funding_rate"]
    fd = f.copy(); fd.index = (fd.index - pd.Timedelta(seconds=1)).tz_localize(None).normalize() + pd.Timedelta(days=1)
    F = fd.groupby(level=0).sum()
    df = pd.concat({"spot": s, "perp": p, "F": F}, axis=1, sort=True).dropna()
    df["F_bar"] = df["F"].shift(-1)
    return df.dropna()


ev._holdout_guard("S001")  # logs the single look; raises if already used
legs = [sim_pair(load_full(c).loc["2022-12-26":], "W", 7.5) for c in ["BTCUSDT", "ETHUSDT"]]
r = pd.concat(legs, axis=1).mean(axis=1).loc["2023-01-01":]
s = ev.summarize(r)
tb = data.fred("DTB3") / 100
out = {"stats": {k: s[k] for k in ["start", "end", "cagr", "ann_vol", "sharpe", "nw_t", "max_dd", "sharpe_ci95"]},
       "by_year": {str(y): float((1 + g).prod() - 1) for y, g in r.groupby(r.index.year)},
       "tbill_avg_yield_by_year": {str(y): float(g.mean()) for y, g in tb.loc["2023":].groupby(tb.loc["2023":].index.year)},
       "worst_day": float(r.min())}
(ROOT / "results" / "E005_holdout.json").write_text(json.dumps(out, indent=1, default=str))
print(json.dumps(out, indent=1, default=str))
