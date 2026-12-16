"""E042: leveraged-ETF volatility decay pair (H050). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402

TB = (data.fred("DTB3") / 100).ffill()


def nw(x, lags=3):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def run(bull, bear, fee, freq="M"):
    P = ev.discovery(data.yahoo_panel([bull, bear, "SPY"], start="2006-01-01")).dropna()
    first = {c: str(P[c].first_valid_index().date()) for c in P.columns}
    reb = P.groupby(P.index.to_period("W-FRI" if freq == "W" else "M")).tail(1).index
    rows = []
    for a, b in zip(reb[:-1], reb[1:]):
        rb, rr = P.loc[b, bull] / P.loc[a, bull] - 1, P.loc[b, bear] / P.loc[a, bear] - 1
        yrs = (b - a).days / 365
        rf = float(TB.asof(a)) * yrs
        # turnover: legs drift apart and are reset each period; unit turnover ~ |0.5 rb - 0.5 rr| plus nothing else
        turn = abs(0.5 * rb - 0.5 * rr)
        net = -(0.5 * rb + 0.5 * rr) + rf - fee * yrs - turn * 5e-4
        rows.append({"date": b, "net": net, "spy": P.loc[b, "SPY"] / P.loc[a, "SPY"] - 1 - rf})
    return pd.DataFrame(rows).set_index("date"), first


res = {}
per_year = {"M": 12, "W": 52}
for v, (bu, be, fee, fq) in {"V1": ("SSO", "SDS", 0.03, "M"), "V2": ("SSO", "SDS", 0.06, "M"), "V3": ("QLD", "QID", 0.03, "M"),
                              "V4": ("SSO", "SDS", 0.03, "W")}.items():
    df, first = run(bu, be, fee, fq)
    m, t = nw(df.net); eq = (1 + df.net).cumprod(); k = per_year[fq]
    f = sm.OLS(df.net, sm.add_constant(df.spy)).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
    res[v] = {"first_dates": first, "periods": len(df), "start": str(df.index[0].date()), "ann_mean_pct": m * k * 100, "nw_t": t,
              "ann_2013_22_pct": float(df.net.loc["2013":].mean()) * k * 100, "sharpe": float(df.net.mean() / df.net.std() * np.sqrt(k)),
              "max_dd": float((eq / eq.cummax() - 1).min()), "worst_period_pct": float(df.net.min()) * 100,
              "worst_date": str(df.net.idxmin().date()), "beta_spy": float(f.params["spy"]), "alpha_t": float(f.tvalues["const"])}
r = res["V1"]
res["reject"] = {"c1": r["nw_t"] < 2.0, "c2": r["ann_2013_22_pct"] <= 0, "c3": r["sharpe"] < 0.5, "c4": res["V2"]["ann_mean_pct"] <= 0}
print(json.dumps(res, indent=1))
(ROOT / "results" / "E042.json").write_text(json.dumps(res, indent=1))
