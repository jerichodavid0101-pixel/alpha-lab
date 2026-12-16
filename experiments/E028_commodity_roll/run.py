"""E028: commodity ETF roll pressure (H008). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402

P = ev.discovery(data.yahoo_panel(["USO", "USL", "UNG", "UNL"], start="2006-01-01"))
COST = 2 * (2e-4 + 10e-4)  # 4 turnover units: 2 on the liquid leg at 2 bp, 2 on the thin leg at 10 bp


def nw(x, lags=2):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def events(strip, front, d0, d1):
    px = P[[strip, front]].dropna()
    rows = []
    for _, g in px.groupby(px.index.to_period("M")):
        prev_end = px.index[px.index < g.index[0]]
        if len(g) <= d1 or len(prev_end) == 0:
            continue
        a = prev_end[-1] if d0 == 0 else g.index[d0 - 1]
        b = g.index[d1 - 1]
        s = (px.loc[b, strip] / px.loc[a, strip] - 1) - (px.loc[b, front] / px.loc[a, front] - 1)
        rows.append({"date": b, "gross": s, "net": s - COST})
    return pd.DataFrame(rows).set_index("date")


res = {}
for v, args in {"V1": ("USL", "USO", 4, 9), "V2": ("UNL", "UNG", 4, 9), "V3": ("USL", "USO", 0, 4)}.items():
    e = events(*args)
    m, t = nw(e.net)
    res[v] = {"events": len(e), "start": str(e.index[0].date()), "gross_mean_bp": float(e.gross.mean()) * 1e4,
              "net_mean_bp": m * 1e4, "nw_t": t, "net_2013_22_bp": float(e.net.loc["2013":].mean()) * 1e4,
              "net_2006_12_bp": float(e.net.loc[:"2012"].mean()) * 1e4, "hit": float((e.net > 0).mean())}
px = P[["USL", "USO"]].dropna(); r = px.pct_change().dropna(); s = r.USL - r.USO
k = s.groupby(s.index.to_period("M")).cumcount() + 1
dum = ((k >= 5) & (k <= 9)).astype(float)
f = sm.OLS(s, sm.add_constant(dum)).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
res["V4"] = {"window_minus_other_bp_per_day": float(f.params.iloc[1]) * 1e4, "t": float(f.tvalues.iloc[1]), "days": len(s)}
res["reject"] = {"c1": res["V1"]["net_mean_bp"] <= 0 or res["V1"]["nw_t"] < 2.0, "c2": res["V1"]["net_2013_22_bp"] <= 0,
                 "c3": res["V2"]["gross_mean_bp"] <= 0, "c4": res["V4"]["t"] < 2.0}
print(json.dumps(res, indent=1))
(ROOT / "results" / "E028.json").write_text(json.dumps(res, indent=1))
