"""E020: BAB in sector ETFs. Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402

SECT = "XLB XLE XLF XLI XLK XLP XLU XLV XLY".split()
P = ev.discovery(data.yahoo_panel(SECT + ["SPY"], start="1998-12-01"))
R = P.pct_change()
me = P.groupby(P.index.to_period("M")).tail(1).index
TB = (data.fred("DTB3") / 100).ffill()  # BAB uses excess returns: finance the net dollar position at T-bill


def nw(x, lags=3):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def run(k_n, win, rank_w=False):
    rows = []; prev = pd.Series(0.0, index=SECT)
    for a, b in zip(me[:-1], me[1:]):
        hist = R.loc[:a].tail(win)
        if len(hist.dropna()) < min(200, win - 10):
            continue
        cov = hist[SECT].apply(lambda c: c.cov(hist.SPY)); beta = cov / hist.SPY.var()
        if rank_w:
            z = beta.rank(); z = z - z.mean(); wl = (-z).clip(lower=0); ws = z.clip(lower=0)
            wl, ws = wl / wl.sum(), ws / ws.sum()
        else:
            o = beta.sort_values(); wl = pd.Series(0.0, index=SECT); ws = wl.copy()
            wl[o.index[:k_n]] = 1 / k_n; ws[o.index[-k_n:]] = 1 / k_n
        bl, bs = (wl * beta).sum(), (ws * beta).sum()
        w = wl / bl - ws / bs
        fwd = P.loc[b, SECT] / P.loc[a, SECT] - 1; spy = P.loc[b, "SPY"] / P.loc[a, "SPY"] - 1
        turn = (w - prev).abs().sum(); prev = w
        rf = float(TB.asof(a)) * ((b - a).days / 360)
        exc = fwd - rf
        rows.append({"date": b, "net": float((w * exc).sum() - turn * 3e-4), "spy": spy - rf, "net_dollar": float(w.sum())})
    return pd.DataFrame(rows).set_index("date")


res = {}
for k, args in {"V1": (3, 252), "V2": (2, 252), "V3": (3, 126), "V4": (3, 252, True)}.items():
    df = run(*args)
    m, t = nw(df.net); m2, t2 = nw(df.net.loc["2013":])
    f = sm.OLS(df.net, sm.add_constant(df.spy)).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
    eq = (1 + df.net).cumprod()
    res[k] = {"months": int(len(df)), "mean_pct": m * 100, "nw_t": t, "2013_2022": [m2 * 100, t2],
              "sharpe": float(df.net.mean() / df.net.std() * np.sqrt(12)), "max_dd": float((eq / eq.cummax() - 1).min()),
              "alpha_t": float(f.tvalues["const"]), "beta_realized": float(f.params["spy"])}
    print(k, json.dumps(res[k]))
(ROOT / "results" / "E020.json").write_text(json.dumps(res, indent=1))
