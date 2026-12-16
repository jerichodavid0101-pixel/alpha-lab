"""E034: mid-month Treasury coupon reinvestment demand (H034). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402


def nw(x, lags=2):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def tag(idx):
    s = pd.Series(idx, index=idx); W = set(); ME = set()
    for _, g in s.groupby(idx.to_period("M")):
        d = g.index
        mid = d[d.day <= 15]
        if len(mid):
            j = idx.get_loc(mid[-1]); W.add(idx[j])
            if j + 1 < len(idx): W.add(idx[j + 1])
        jL = idx.get_loc(d[-1])
        for k in (jL - 2, jL - 1, jL, jL + 1):
            if 0 <= k < len(idx): ME.add(idx[k])
    return W, ME


def test(tkr, start=None, end=None):
    px = ev.discovery(data.yahoo(tkr)["adjclose"].dropna())
    if start: px = px.loc[start:]
    if end: px = px.loc[:end]
    r = px.pct_change().dropna(); W, ME = tag(r.index)
    keep = [d for d in r.index if d in W or d not in ME]; r = r.loc[keep]
    dmy = pd.Series([1.0 if d in W else 0.0 for d in r.index], index=r.index)
    f = sm.OLS(r, sm.add_constant(dmy)).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
    r2, d2 = r.loc["2013":], dmy.loc["2013":]
    wr = r[dmy == 1]
    ev_ret = wr.groupby(wr.index.to_period("M")).apply(lambda x: (1 + x).prod() - 1) - 4e-4
    refund = wr[wr.index.month.isin([2, 5, 8, 11])]; other = wr[~wr.index.month.isin([2, 5, 8, 11])]
    out = {"first_date": str(px.index[0].date()), "w_days": int(dmy.sum()), "w_mean_bp": float(wr.mean()) * 1e4,
           "other_mean_bp": float(r[dmy == 0].mean()) * 1e4, "diff_bp": float(f.params.iloc[1]) * 1e4, "diff_t": float(f.tvalues.iloc[1]),
           "diff_2013_22_bp": float(r2[d2 == 1].mean() - r2[d2 == 0].mean()) * 1e4,
           "strat_net_bp_per_event": nw(ev_ret)[0] * 1e4, "strat_t": nw(ev_ret)[1],
           "refund_w_bp": float(refund.mean()) * 1e4, "other_w_bp": float(other.mean()) * 1e4,
           "refund_vs_other_t": float(stats.ttest_ind(refund, other, equal_var=False).statistic)}
    return out


res = {"V1": test("TLT"), "V3": test("VUSTX", "1987-01-01", "2002-06-30"), "V4": test("ZN=F"), "IEF": test("IEF")}
res["V2"] = {k: res["V1"][k] for k in ("refund_w_bp", "other_w_bp", "refund_vs_other_t")}
r = res["V1"]
res["reject"] = {"c1": r["diff_t"] < 2.0, "c2": r["diff_2013_22_bp"] <= 0, "c3": res["V3"]["diff_bp"] <= 0,
                 "c4": r["refund_w_bp"] <= r["other_w_bp"]}
print(json.dumps(res, indent=1))
(ROOT / "results" / "E034.json").write_text(json.dumps(res, indent=1))
