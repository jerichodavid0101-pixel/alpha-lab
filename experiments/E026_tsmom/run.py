"""E026: cross-asset time-series momentum (H006). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402

A = "SPY EFA EEM TLT IEF GLD DBC UUP".split()
P = ev.discovery(data.yahoo_panel(A, start="2001-01-01"))
R = P.pct_change(fill_method=None)
TB = (data.fred("DTB3") / 100).ffill()
me = P.groupby(P.index.to_period("M")).tail(1).index


def nw(x, lags=3):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def run(look, scale=True):
    rows = []; prev = pd.Series(0.0, index=A)
    for i in range(12, len(me) - 1):
        a, b, a0 = me[i], me[i + 1], me[i - look]
        hist13 = P.loc[me[i - 12], A].notna() & P.loc[a, A].notna() & P.loc[a0, A].notna()
        av = [x for x in A if hist13[x] and pd.notna(P.loc[b, x])]
        if a < pd.Timestamp("2002-07-31") or len(av) < 3:
            continue
        cash_look = float(TB.loc[a0:a].mean()) * ((a - a0).days / 360)
        sig = np.sign(P.loc[a, av] / P.loc[a0, av] - 1 - cash_look)
        if scale:
            vol = R.loc[:a, av].tail(60).std() * np.sqrt(252)
            w = sig * (0.10 / vol) / len(av)
        else:
            w = sig / len(av)
        g = w.abs().sum()
        if g > 3:
            w = w * 3 / g
        w = w.reindex(A).fillna(0.0)
        rf = float(TB.asof(a)) * ((b - a).days / 360)
        exc = (P.loc[b, A] / P.loc[a, A] - 1 - rf).fillna(0.0)
        turn = (w - prev).abs().sum(); prev = w
        rows.append({"date": b, "net": float((w * exc).sum() - turn * 3e-4), "spy": exc["SPY"], "tlt": exc["TLT"],
                     "gross": float(w.abs().sum()), "n": len(av)})
    return pd.DataFrame(rows).set_index("date")


res = {}
for v, args in {"V1": (12,), "V2": (6,), "V3": (3,), "V4": (12, False)}.items():
    df = run(*args)
    m, t = nw(df.net); eq = (1 + df.net).cumprod()
    f = sm.OLS(df.net, sm.add_constant(df[["spy", "tlt"]])).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
    res[v] = {"months": len(df), "start": str(df.index[0].date()), "mean_pct": m * 100, "nw_t": t,
              "ann_vol_pct": float(df.net.std() * np.sqrt(12) * 100),
              "mean_2013_22_pct": float(df.net.loc["2013":].mean()) * 100,
              "t_2013_22": nw(df.net.loc["2013":])[1],
              "sharpe": float(df.net.mean() / df.net.std() * np.sqrt(12)), "max_dd": float((eq / eq.cummax() - 1).min()),
              "alpha_t": float(f.tvalues["const"]), "b_spy": float(f.params["spy"]), "b_tlt": float(f.params["tlt"]),
              "avg_gross": float(df.gross.mean()),
              "by_year_pct": {int(y): float(x) * 100 for y, x in df.net.groupby(df.index.year).apply(lambda s: (1 + s).prod() - 1).items()}}
r = res["V1"]
res["reject"] = {"c1": r["nw_t"] < 2.0, "c2": r["mean_2013_22_pct"] <= 0, "c3": r["sharpe"] < 0.4, "c4": r["alpha_t"] < 1.5}
print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "by_year_pct"} if isinstance(v, dict) else v for k, v in res.items()}, indent=1))
print("V1 by year", {k: round(x, 1) for k, x in res["V1"]["by_year_pct"].items()})
(ROOT / "results" / "E026.json").write_text(json.dumps(res, indent=1))
