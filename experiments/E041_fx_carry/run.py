"""E041: FX carry via currency ETFs (H043). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402

MAP = {"FXA": "AU", "FXB": "GB", "FXC": "CA", "FXE": "EZ", "FXF": "CH", "FXY": "JP"}
P = ev.discovery(data.yahoo_panel(list(MAP) + ["SPY"], start="2005-12-01"))
first = {c: str(P[c].first_valid_index().date()) for c in P.columns}
RATE = pd.concat({k: data.fred(f"IR3TIB01{v}M156N") for k, v in MAP.items()}, axis=1)
TB = (data.fred("DTB3") / 100).ffill()
me = P.groupby(P.index.to_period("M")).tail(1).index
A = list(MAP)


def nw(x, lags=3):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def run(k=2, long_only=False, rank=False):
    rows = []; prev = pd.Series(0.0, index=A)
    for a, b in zip(me[:-1], me[1:]):
        if a < pd.Timestamp("2007-03-01"):
            continue
        lag = (a.to_period("M") - 2).to_timestamp()
        rt = RATE.loc[:lag].iloc[-1]
        o = rt.sort_values()
        w = pd.Series(0.0, index=A)
        if rank:
            z = o.rank(); z = z - z.mean(); w[z.index] = z / z.abs().sum() * 2
        else:
            w[o.index[-k:]] = 1 / k
            if not long_only:
                w[o.index[:k]] = -1 / k
        rf = float(TB.asof(a)) * ((b - a).days / 360)
        ret = P.loc[b, A] / P.loc[a, A] - 1
        turn = (w - prev).abs().sum(); prev = w
        gross = float((w * ret).sum()) - (rf * w.sum())  # financing on net long dollars
        rows.append({"date": b, "net": gross - turn * 5e-4, "spy": P.loc[b, "SPY"] / P.loc[a, "SPY"] - 1 - rf,
                     "long": ",".join(o.index[-k:])})
    return pd.DataFrame(rows).set_index("date")


res = {"first_dates": first}
for v, kw in {"V1": {}, "V2": {"k": 3}, "V3": {"long_only": True}, "V4": {"rank": True}}.items():
    df = run(**kw)
    m, t = nw(df.net); eq = (1 + df.net).cumprod()
    f = sm.OLS(df.net, sm.add_constant(df.spy)).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
    res[v] = {"months": len(df), "start": str(df.index[0].date()), "mean_pct": m * 100, "nw_t": t,
              "mean_2013_22_pct": float(df.net.loc["2013":].mean()) * 100, "sharpe": float(df.net.mean() / df.net.std() * np.sqrt(12)),
              "max_dd": float((eq / eq.cummax() - 1).min()), "alpha_t": float(f.tvalues["const"]), "beta_spy": float(f.params["spy"]),
              "ret_2008_pct": float((1 + df.net.loc["2008"]).prod() - 1) * 100,
              "most_common_long": df.long.value_counts().index[0]}
r = res["V1"]
res["reject"] = {"c1": r["nw_t"] < 2.0, "c2": r["mean_2013_22_pct"] <= 0, "c3": r["sharpe"] < 0.4, "c4": r["alpha_t"] < 1.5}
print(json.dumps(res, indent=1))
(ROOT / "results" / "E041.json").write_text(json.dumps(res, indent=1))
