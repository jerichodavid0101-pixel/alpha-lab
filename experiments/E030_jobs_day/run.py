"""E030: equity premium on jobs-report days (H028). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402

P = ev.discovery(data.yahoo_panel(["SPY", "TLT", "IWM"], start="1993-06-01"))
TD = P["SPY"].dropna().index


def release_days():
    out = []
    for m in pd.period_range("1993-12", "2022-11", freq="M"):
        d12 = pd.Timestamp(m.year, m.month, 12)
        sat = d12 + pd.Timedelta(days=(5 - d12.dayofweek) % 7)  # Saturday ending the Sun-Sat week
        fri = sat + pd.Timedelta(days=6 + 14)  # third Friday after that Saturday
        prior = TD[TD <= fri]
        if len(prior):
            out.append(prior[-1])
    return pd.DatetimeIndex(sorted(set(out)))


REL = release_days()
CHECK = {"2010-02-05", "2022-10-07", "2022-12-02", "2019-07-05", "2015-01-09"}  # known actual release dates


def nw(x, lags=2):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def test(tkr, days):
    r = P[tkr].pct_change().dropna()
    d = r.index.isin(days).astype(float)
    f = sm.OLS(r, sm.add_constant(d)).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
    r2 = r.loc["2013":]; d2 = r2.index.isin(days).astype(float)
    ev_r = r[r.index.isin(days)] - 4e-4
    m, t = nw(ev_r)
    return {"events": int(d.sum()), "start": str(r.index[0].date()), "release_mean_bp": float(r[d == 1].mean()) * 1e4,
            "other_mean_bp": float(r[d == 0].mean()) * 1e4, "diff_bp": float(f.params.iloc[1]) * 1e4,
            "diff_t": float(f.tvalues.iloc[1]),
            "diff_2013_22_bp": float(r2[d2 == 1].mean() - r2[d2 == 0].mean()) * 1e4,
            "strat_net_bp": m * 1e4, "strat_t": t, "hit": float((ev_r > 0).mean())}


res = {"date_check": {d: bool(pd.Timestamp(d) in REL) for d in CHECK}}
res["V1"] = test("SPY", REL); res["V2"] = test("TLT", REL)
prev = pd.DatetimeIndex([TD[TD.get_loc(d) - 1] for d in REL if TD.get_loc(d) > 0])
res["V3"] = test("SPY", prev); res["V4"] = test("IWM", REL)
r = res["V1"]
res["reject"] = {"c1": r["diff_t"] < 2.0, "c2": r["diff_2013_22_bp"] <= 0, "c3": r["strat_net_bp"] <= 0 or r["strat_t"] < 2.0,
                 "c4": res["V4"]["diff_bp"] <= 0}
print(json.dumps(res, indent=1))
(ROOT / "results" / "E030.json").write_text(json.dumps(res, indent=1))
