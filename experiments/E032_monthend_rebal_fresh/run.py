"""E032: month-end rebalancing reversal on fresh markets (H031). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402

PAIRS = {"P1": ("XIU.TO", "XBB.TO", 5e-4), "P2": ("ISF.L", "IGLT.L", 5e-4), "P3": ("EFA", "BWX", 2e-4), "P4": ("VTI", "BND", 2e-4)}


def nw(x, lags=2):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def events(eq, bd, cost):
    px = ev.discovery(pd.concat([data.yahoo(eq)["adjclose"].rename("e"), data.yahoo(bd)["adjclose"].rename("b")], axis=1).dropna())
    rows = []; months = list(px.groupby(px.index.to_period("M")))
    for (_, prev), (per, g) in zip(months[:-1], months[1:]):
        if len(g) < 6:
            continue
        p0, t0, L = prev.index[-1], g.index[-4], g.index[-1]
        D = (px.e[t0] / px.e[p0] - 1) - (px.b[t0] / px.b[p0] - 1)
        s = -np.sign(D)
        spread = s * ((px.e[L] / px.e[t0] - 1) - (px.b[L] / px.b[t0] - 1))
        rows.append({"date": L, "net": spread - 4 * cost})
    return pd.DataFrame(rows).set_index("date"), str(px.index[0].date())


res = {}; series = {}
for k, (eq, bd, c) in PAIRS.items():
    e, start = events(eq, bd, c)
    m, t = nw(e.net); series[k] = e.net.groupby(e.index.to_period("M")).sum()
    res[k] = {"pair": f"{eq}/{bd}", "first_date": start, "events": len(e), "net_mean_bp": m * 1e4, "nw_t": t,
              "net_2013_22_bp": float(e.net.loc["2013":].mean()) * 1e4, "hit": float((e.net > 0).mean())}
pool = pd.concat(series, axis=1).mean(axis=1)
m, t = nw(pool); res["pooled"] = {"months": len(pool), "mean_bp": m * 1e4, "nw_t": t}
r = res["P1"]
res["reject"] = {"c1": r["net_mean_bp"] <= 0 or r["nw_t"] < 2.0, "c2": r["net_2013_22_bp"] <= 0,
                 "c3": sum(res[k]["net_mean_bp"] > 0 for k in PAIRS) < 3, "c4": t < 2.0}
print(json.dumps(res, indent=1))
(ROOT / "results" / "E032.json").write_text(json.dumps(res, indent=1))
