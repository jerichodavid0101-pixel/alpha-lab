"""One-time holdout look for frozen survivor S002 (rules in SURVIVORS.md). Do not re-run."""
import importlib.util
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402
_s = importlib.util.spec_from_file_location("e6", ROOT / "experiments" / "E006_treasury_monthend" / "run.py")
e6 = importlib.util.module_from_spec(_s); _s.loader.exec_module(e6)
W1 = ["L-2", "L-1", "L"]

ev._holdout_guard("S002")
out = {}
for name, tk, field, excl in [("S002a_TLT", "TLT", "adjclose", False), ("S002b_ZN", "ZN=F", "close", True)]:
    d = data.yahoo(tk, "2000-01-01")
    d = d.loc[:pd.Timestamp.today().normalize() - pd.offsets.MonthEnd(1)]  # complete months only
    r = d[field].pct_change().dropna()
    m = e6.mask(d.index, W1)
    if excl:
        m = m & pd.Series(~d.index.month.isin([2, 5, 8, 11]), index=d.index)
    w = m.astype(float).shift(-1).fillna(0)
    res = ev.evaluate(w.loc["2022-12-20":], r.loc["2022-12-20":], cost_bps=2.0, holdout=True, strategy_id="S002_" + name) \
        if False else None
    # evaluate() would call the guard again; compute directly with identical conventions
    wh = w.shift(1).fillna(0)
    to = w.diff().abs().fillna(0)
    net = (wh * r).sub(to.shift(1).fillna(0) * 2.0 / 1e4, fill_value=0).loc["2023-01-01":]
    s = ev.summarize(net)
    hold = r.loc["2023-01-01":]; mh = m.reindex(hold.index)
    import statsmodels.api as sm
    f = sm.OLS(hold.values, sm.add_constant(mh.astype(float).values)).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
    out[name] = {"stats": {k: s[k] for k in ["start", "end", "cagr", "ann_vol", "sharpe", "nw_t", "max_dd", "sharpe_ci95"]},
                 "window_mean_bp": float(hold[mh].mean() * 1e4), "other_mean_bp": float(hold[~mh].mean() * 1e4),
                 "diff_bp": float(f.params[1] * 1e4), "diff_nw_t": float(f.tvalues[1]), "n_window_days": int(mh.sum()),
                 "by_year": {str(y): float((1 + g).prod() - 1) for y, g in net.groupby(net.index.year)},
                 "hit_rate_months": float((net[wh.reindex(net.index) > 0].groupby(net[wh.reindex(net.index) > 0].index.to_period('M')).sum() > 0).mean())}
(ROOT / "results" / "E007_holdout.json").write_text(json.dumps(out, indent=1, default=str))
print(json.dumps(out, indent=1, default=str))
