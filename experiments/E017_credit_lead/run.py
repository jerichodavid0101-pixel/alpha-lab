"""E017: credit spread lead of equities. Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402


def reg(y, x, lags=4):
    d = pd.concat([y.rename("y"), x.rename("x")], axis=1, sort=True).dropna()
    f = sm.OLS(d.y, sm.add_constant(d.x)).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params["x"]), float(f.tvalues["x"]), int(len(d))


spy = ev.discovery(data.yahoo("SPY", "1993-01-01")["adjclose"])
cal = spy.index
mons = cal[cal.dayofweek == 0]
# Monday-close to next Monday-close SPY returns (if Monday holiday, use first trading day of week)
wk = pd.Series(cal, index=cal).groupby(cal.to_period("W-SUN")).min()
wk = wk[wk.index.start_time >= "1993-02-01"]
spy_w = spy.reindex(wk.values).pct_change().shift(-1)  # return from this week's first day to next week's first day
spy_w.index = wk.index
res = {}


def spread_signal(series, lag_weeks):
    s = series.dropna()
    fri = s.groupby(s.index.to_period("W-SUN")).last()  # last value of each week (usually Friday)
    sig = fri.diff(lag_weeks)
    # value of week w-1 is usable at start of week w (published next business day)
    return sig.shift(1)


baa = data.fred("BAA10Y"); q = data.fred("DBAA") - data.fred("DAAA")
for k, (series, lag) in {"V1": (baa, 1), "V2": (baa, 4), "V3": (q, 1)}.items():
    sig = spread_signal(series, lag).reindex(spy_w.index)
    b, t, n = reg(spy_w, sig); b2, t2, _ = reg(spy_w.loc["2013":], sig.loc["2013":])
    ex = ~spy_w.index.year.isin([2008, 2020]); b3, t3, _ = reg(spy_w[ex], sig[ex])
    w = (sig <= 0).astype(float).where(sig.notna())
    d = pd.concat([w.rename("w"), spy_w.rename("r")], axis=1).dropna()
    net = d.w * d.r - d.w.diff().abs().fillna(0) * 2e-4
    sh = lambda x: float(x.mean() / x.std() * np.sqrt(52))
    res[k] = {"slope": b, "t": t, "n_weeks": n, "t_2013_2022": t2, "slope_ex_08_20": b3, "t_ex_08_20": t3,
              "strategy_sharpe": sh(net), "bh_sharpe": sh(d.r), "time_in_market": float(d.w.mean()),
              "strategy_sharpe_2013_2022": sh(net.loc["2013":]), "bh_sharpe_2013_2022": sh(d.r.loc["2013":])}
    print(k, json.dumps(res[k]))
# V4 daily HYG residual -> next day SPY
hyg = ev.discovery(data.yahoo("HYG", "2007-01-01")["adjclose"]).pct_change()
rs = spy.pct_change().reindex(hyg.index)
beta = (hyg.rolling(252).cov(rs) / rs.rolling(252).var()).shift(1)
resid = hyg - beta * rs
b, t, n = reg(rs.shift(-1), resid, lags=5); b2, t2, _ = reg(rs.shift(-1).loc["2013":], resid.loc["2013":], 5)
w = (resid > 0).astype(float).where(resid.notna())
net = (w * rs.shift(-1) - w.diff().abs() * 2e-4).dropna()
res["V4"] = {"slope": b, "t": t, "n_days": n, "t_2013_2022": t2,
             "strategy_sharpe": float(net.mean() / net.std() * np.sqrt(252)),
             "bh_sharpe": float(rs.reindex(net.index).mean() / rs.reindex(net.index).std() * np.sqrt(252))}
print("V4", json.dumps(res["V4"]))
(ROOT / "results" / "E017.json").write_text(json.dumps(res, indent=1))
