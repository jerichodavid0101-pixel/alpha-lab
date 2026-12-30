"""E060: country ETF cross-sectional momentum (H065). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402

TK = "EWA EWC EWD EWG EWH EWI EWJ EWK EWL EWM EWN EWO EWP EWQ EWS EWU EWW EWT EWY EWZ".split()
C, BORROW = 10 / 1e4, 0.01 / 12


def nw(x, lags=6):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


P = {}
for t in TK:
    d = data.yahoo(t, "1990-01-01")["adjclose"]
    d = d[d.index < ev.HOLDOUT_START]
    print(t, "first", d.index[0].date())
    P[t] = d.resample("ME").last()
P = pd.DataFrame(P)
R = P.pct_change(fill_method=None)
fwd = R.shift(-1)
avail = P.notna() & P.shift(12).notna() & fwd.notna()
ew = fwd.where(avail).mean(axis=1)


def run(look, skip, long_only=False):
    sig = (P.shift(skip) / P.shift(look) - 1).where(avail)
    rk = sig.rank(axis=1, ascending=False)
    n = avail.sum(axis=1)
    L = (rk <= 4); S = (rk > n.values[:, None] - 4) & avail
    wL = L.div(L.sum(axis=1).replace(0, np.nan), axis=0).fillna(0)
    wS = S.div(S.sum(axis=1).replace(0, np.nan), axis=0).fillna(0)
    xs = fwd.sub(ew, axis=0).fillna(0)
    rl = (wL * xs).sum(axis=1); rs = (wS * xs).sum(axis=1)
    tl = (wL - wL.shift(1).fillna(0)).abs().sum(axis=1); ts = (wS - wS.shift(1).fillna(0)).abs().sum(axis=1)
    if long_only:
        net = rl - C * tl
    else:
        net = rl - rs - C * (tl + ts) - BORROW
    ok = (n >= 8) & (net.index >= "1997-12-31") & fwd.notna().any(axis=1)
    net = net[ok]
    m, t = nw(net)
    return {"months": int(len(net)), "first": str(net.index[0].date()), "avg_etfs": float(n[ok].mean()),
            "net_mean_pct": m * 100, "nw_t": t, "net_sharpe": float(net.mean() / net.std() * np.sqrt(12)),
            "1997_2009": [nw(net.loc[:"2009"])[0] * 100, nw(net.loc[:"2009"])[1]],
            "2010_2022": [nw(net.loc["2010":])[0] * 100, nw(net.loc["2010":])[1]],
            "avg_turnover": float((tl if long_only else tl + ts)[ok].mean()), "worst_month_pct": float(net.min() * 100)}


res = {"V1": run(12, 1), "V2": run(6, 1), "V3_long_only": run(12, 1, True), "V4": run(3, 0)}
for k, v in res.items():
    print(k, v)
(ROOT / "results" / "E060.json").write_text(json.dumps(res, indent=1))
