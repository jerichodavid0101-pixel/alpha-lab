"""E024: real-yield momentum timing for gold (H023). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402

RY = ev.discovery(data.fred("DFII10").dropna())
TB = (data.fred("DTB3") / 100).ffill()


def nw(x, lags=3):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def run(tkr, look, short=True, excess_already=False):
    px = ev.discovery(data.yahoo(tkr, "2002-01-01")["adjclose"].dropna())
    me = px.groupby(px.index.to_period("M")).tail(1).index
    rows = []; prev = 0.0
    for i in range(look, len(me) - 1):
        a, b, a0 = me[i], me[i + 1], me[i - look]
        if a0 < RY.index[0]:
            continue
        chg = float(RY.asof(a) - RY.asof(a0))
        pos = 1.0 if chg < 0 else (-1.0 if short else 0.0)
        rf = 0.0 if excess_already else float(TB.asof(a)) * ((b - a).days / 360)
        r = px[b] / px[a] - 1 - rf
        rows.append({"date": b, "net": pos * r - abs(pos - prev) * 3e-4, "bh": r, "pos": pos}); prev = pos
    return pd.DataFrame(rows).set_index("date")


res = {}
for v, args in {"V1": ("GLD", 1), "V2": ("GLD", 3), "V3": ("GLD", 1, False), "V4": ("GC=F", 1, True, True)}.items():
    df = run(*args)
    m, t = nw(df.net); f = sm.OLS(df.net, sm.add_constant(df.bh)).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
    res[v] = {"months": len(df), "start": str(df.index[0].date()), "mean_pct": m * 100, "nw_t": t,
              "mean_2013_22_pct": float(df.net.loc["2013":].mean()) * 100,
              "sharpe": float(df.net.mean() / df.net.std() * np.sqrt(12)),
              "bh_sharpe": float(df.bh.mean() / df.bh.std() * np.sqrt(12)),
              "alpha_pct": float(f.params["const"]) * 100, "alpha_t": float(f.tvalues["const"]),
              "frac_long": float((df.pos > 0).mean())}
r = res["V1"]
res["reject"] = {"c1": r["nw_t"] < 2.0, "c2": r["mean_2013_22_pct"] <= 0, "c3": r["alpha_t"] < 1.5,
                 "c4": res["V4"]["mean_pct"] <= 0}
print(json.dumps(res, indent=1))
(ROOT / "results" / "E024.json").write_text(json.dumps(res, indent=1))
