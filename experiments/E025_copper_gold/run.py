"""E025: copper/gold ratio lead for Treasury yields (H016). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402

HG = ev.discovery(data.yahoo("HG=F", "2000-06-01")["adjclose"].dropna())
GC = ev.discovery(data.yahoo("GC=F", "2000-06-01")["adjclose"].dropna())
LR = np.log(HG / GC).dropna()
TB = (data.fred("DTB3") / 100).ffill()
Y10 = ev.discovery(data.fred("DGS10").dropna())


def nw(x, lags=3):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def run(tkr, look, excess_already=False):
    px = ev.discovery(data.yahoo(tkr, "2000-06-01")["adjclose"].dropna())
    me = px.groupby(px.index.to_period("M")).tail(1).index
    rows = []; prev = 0.0
    for i in range(look, len(me) - 1):
        a, b, a0 = me[i], me[i + 1], me[i - look]
        if a0 < LR.index[0]:
            continue
        sig = float(LR.asof(a) - LR.asof(a0))
        pos = -1.0 if sig > 0 else 1.0
        rf = 0.0 if excess_already else float(TB.asof(a)) * ((b - a).days / 360)
        r = px[b] / px[a] - 1 - rf
        rows.append({"date": b, "net": pos * r - abs(pos - prev) * 2e-4, "bh": r, "sig": sig,
                     "dy_bp": float(Y10.asof(b) - Y10.asof(a)) * 100}); prev = pos
    return pd.DataFrame(rows).set_index("date")


res = {}
for v, args in {"V1": ("IEF", 1), "V2": ("IEF", 3), "V3": ("ZN=F", 1, True)}.items():
    df = run(*args)
    m, t = nw(df.net); f = sm.OLS(df.net, sm.add_constant(df.bh)).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
    res[v] = {"months": len(df), "start": str(df.index[0].date()), "mean_pct": m * 100, "nw_t": t,
              "mean_2013_22_pct": float(df.net.loc["2013":].mean()) * 100,
              "sharpe": float(df.net.mean() / df.net.std() * np.sqrt(12)),
              "alpha_t": float(f.tvalues["const"])}
    if v == "V3":
        g = sm.OLS(df.dy_bp, sm.add_constant(df.sig * 100)).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
        res["V4"] = {"slope_bp_per_pct": float(g.params["sig"]), "t": float(g.tvalues["sig"]), "months": len(df)}
r = res["V1"]
res["reject"] = {"c1": r["nw_t"] < 2.0, "c2": r["mean_2013_22_pct"] <= 0, "c3": r["alpha_t"] < 1.5,
                 "c4": res["V3"]["mean_pct"] <= 0 or res["V4"]["slope_bp_per_pct"] <= 0}
print(json.dumps(res, indent=1))
(ROOT / "results" / "E025.json").write_text(json.dumps(res, indent=1))
