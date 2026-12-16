"""E037: pre-holiday effect (H021). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402

UNSCHED = pd.to_datetime(["1985-09-27", "1994-04-27", "2001-09-11", "2001-09-12", "2001-09-13", "2001-09-14", "2004-06-11",
                          "2007-01-02", "2012-10-29", "2012-10-30", "2018-12-05"])


def nw(x, lags=1):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def flags(idx):
    pre, post = set(), set()
    for a, b in zip(idx[:-1], idx[1:]):
        gap = pd.bdate_range(a, b)[1:-1]  # weekdays strictly between
        gap = [g for g in gap if g not in UNSCHED]
        if len(gap):
            pre.add(a); post.add(b)
    return pre, post


def test(tkr, start, end, post=False):
    px = ev.discovery(data.yahoo(tkr, start)["adjclose"].dropna()).loc[:end]
    idx = px.index; pre, pst = flags(idx)
    r = px.pct_change().dropna(); S = pst if post else pre
    dmy = pd.Series(r.index.isin(list(S)).astype(float), index=r.index)
    f = sm.OLS(r, sm.add_constant(dmy)).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
    r2, d2 = r.loc["2013":], dmy.loc["2013":]
    evr = r[dmy == 1] - 4e-4; m, t = nw(evr)
    return {"first_date": str(px.index[0].date()), "events": int(dmy.sum()), "event_mean_bp": float(r[dmy == 1].mean()) * 1e4,
            "other_mean_bp": float(r[dmy == 0].mean()) * 1e4, "diff_bp": float(f.params.iloc[1]) * 1e4, "diff_t": float(f.tvalues.iloc[1]),
            "diff_2013_22_bp": float(r2[d2 == 1].mean() - r2[d2 == 0].mean()) * 1e4 if len(r2) else None,
            "strat_net_bp": m * 1e4, "strat_t": t, "hit": float((evr > 0).mean())}


res = {"V1": test("SPY", "1993-01-01", "2022-12-31"), "V2": test("IWM", "2000-01-01", "2022-12-31"),
       "V3": test("^GSPC", "1950-01-01", "1992-12-31"), "V4": test("SPY", "1993-01-01", "2022-12-31", post=True)}
r = res["V1"]
res["reject"] = {"c1": r["diff_t"] < 2.0, "c2": r["diff_2013_22_bp"] <= 0, "c3": res["V3"]["diff_bp"] <= 0 or res["V3"]["diff_t"] < 2.0,
                 "c4": r["strat_t"] < 2.0}
print(json.dumps(res, indent=1))
(ROOT / "results" / "E037.json").write_text(json.dumps(res, indent=1))
