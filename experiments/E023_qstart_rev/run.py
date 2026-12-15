"""E023: quarter-start stock reversal ex-January (H039). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import evaluate as ev  # noqa: E402

p = pd.read_parquet(ROOT / "data" / "panels" / "us_monthly.parquet")
p = p[p["date"] < ev.HOLDOUT_START]
px = p.pivot_table(index="date", columns="code", values="adjusted_close", aggfunc="last").sort_index()
cl = p.pivot_table(index="date", columns="code", values="close", aggfunc="last").reindex(px.index)
vol = p.pivot_table(index="date", columns="code", values="volume", aggfunc="last").reindex(px.index)
ret = px.pct_change(fill_method=None); ret = ret.where(ret.abs() <= 2.0)
dv = cl * vol
QS3, NONQS = {4, 7, 10}, {2, 3, 5, 6, 8, 9, 11, 12}


def series(lookback, q):
    rk = px / px.shift(lookback) - 1
    out = {}
    for i in range(3, len(px.index) - 1):
        t0, t1 = px.index[i], px.index[i + 1]
        elig = (cl.loc[t0] >= 5) & dv.loc[t0].notna() & rk.loc[t0].notna() & ret.loc[t1].notna()
        u = dv.loc[t0][elig].nlargest(1000).index
        if len(u) < 200:
            continue
        g = pd.qcut(rk.loc[t0, u].rank(method="first"), q, labels=False); n = ret.loc[t1, u]
        out[t1] = float(n[g == 0].mean() - n[g == q - 1].mean())
    return pd.Series(out)


def nw(x, lags=1):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


res = {}
for v, (lb, q) in {"V1": (3, 10), "V2": (3, 5), "V3": (1, 10)}.items():
    s = series(lb, q); m = s.index.month
    a, b = s[np.isin(m, list(QS3))], s[np.isin(m, list(NONQS))]
    w = stats.ttest_ind(a, b, equal_var=False)
    a2, b2 = a.loc["2013":], b.loc["2013":]
    net = a - 4 * 10e-4; mm, tt = nw(net)
    res[v] = {"qs3_mean_pct": a.mean() * 100, "nonqs_mean_pct": b.mean() * 100, "jan_mean_pct": float(s[m == 1].mean()) * 100,
              "diff_pct": (a.mean() - b.mean()) * 100, "diff_t": float(w.statistic),
              "diff_2013_22_pct": (a2.mean() - b2.mean()) * 100, "strat_net_mean_pct": mm * 100, "strat_nw_t": tt,
              "qs3_months": len(a), "qs3_by_month_pct": {int(k): float(s[m == k].mean()) * 100 for k in QS3},
              "qs3_hit": float((net > 0).mean())}
    if v == "V1":
        res["V4_january"] = {"jan_mean_pct": res[v]["jan_mean_pct"], "jan_t": nw(s[m == 1])[1], "n": int((m == 1).sum())}
r = res["V1"]
res["pass"] = {"c1": bool(r["diff_pct"] > 0 and r["diff_t"] >= 2.0), "c2": bool(r["diff_2013_22_pct"] > 0),
               "c3": bool(r["strat_net_mean_pct"] > 0 and r["strat_nw_t"] >= 2.0)}
print(json.dumps(res, indent=1, default=float))
(ROOT / "results" / "E023.json").write_text(json.dumps(res, indent=1, default=float))
