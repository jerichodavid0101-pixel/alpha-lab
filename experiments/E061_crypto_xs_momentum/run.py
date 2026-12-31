"""E061: crypto weekly cross-sectional momentum (H066). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data  # noqa: E402

C, SHORT = 10 / 1e4, 0.15 / 52
FM = json.loads((ROOT / "data" / "cache" / "binance_spot_first_months.json").read_text())
U = json.loads((ROOT / "data" / "cache" / "e061_universe.json").read_text())


def nw(x, lags=4):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


close, qv = {}, {}
for s in U:
    try:
        k = data.binance_monthly("spot_1d", s, max(FM[s][0], "2017-08"), "2023-01")
    except Exception:
        continue
    k = k[k.index < "2023-01-01"]
    close[s], qv[s] = k.close, k.qv
close, qv = pd.DataFrame(close).sort_index(), pd.DataFrame(qv).sort_index()
print("symbols loaded", close.shape[1], close.index[0].date(), close.index[-1].date())
# weekly grid: Saturday daily close (bar starting Saturday 00:00 UTC closes Sunday 00:00)
sat = close.index[close.index.dayofweek == 5]
W = close.reindex(sat)
hist = close.notna().cumsum().reindex(sat)
adv = qv.rolling(28, min_periods=20).mean().reindex(sat)
wret = W.pct_change(fill_method=None).where(lambda x: x.abs() < 5)
fwd = wret.shift(-1)
elig = (hist >= 56) & (adv >= 5e6) & fwd.notna() & W.notna()
rk_liq = adv.where(elig).rank(axis=1, ascending=False)
elig = elig & (rk_liq <= 50)
ew = fwd.where(elig).mean(axis=1)


def run(look, long_only=False):
    sig = (W / W.shift(look) - 1).where(elig)
    q = sig.rank(axis=1, pct=True)
    L, S = q > 0.8, q <= 0.2
    wL = L.div(L.sum(axis=1).replace(0, np.nan), axis=0).fillna(0)
    wS = S.div(S.sum(axis=1).replace(0, np.nan), axis=0).fillna(0)
    xs = fwd.sub(ew, axis=0).where(elig).fillna(0)
    rl, rs = (wL * xs).sum(axis=1), (wS * xs).sum(axis=1)
    tl = (wL - wL.shift(1).fillna(0)).abs().sum(axis=1); ts = (wS - wS.shift(1).fillna(0)).abs().sum(axis=1)
    net = rl - C * tl if long_only else rl - rs - C * (tl + ts) - SHORT
    ok = (L.sum(axis=1) >= 3) & (S.sum(axis=1) >= 3) & (net.index >= "2018-03-01")
    net = net[ok]
    m, t = nw(net)
    return {"weeks": int(len(net)), "first": str(net.index[0].date()), "last": str(net.index[-1].date()),
            "avg_universe": float(elig.sum(axis=1)[ok].mean()), "avg_names_leg": float(L.sum(axis=1)[ok].mean()),
            "net_mean_pct_wk": m * 100, "nw_t": t, "net_sharpe": float(net.mean() / net.std() * np.sqrt(52)),
            "2018_2020": [nw(net.loc[:"2020"])[0] * 100, nw(net.loc[:"2020"])[1]],
            "2021_2022": [nw(net.loc["2021":])[0] * 100, nw(net.loc["2021":])[1]],
            "avg_turnover": float((tl if long_only else tl + ts)[ok].mean()), "worst_week_pct": float(net.min() * 100)}


res = {"V1": run(4), "V2": run(1), "V3": run(12), "V4_long_only": run(4, True)}
for k, v in res.items():
    print(k, v)
(ROOT / "results" / "E061.json").write_text(json.dumps(res, indent=1))
