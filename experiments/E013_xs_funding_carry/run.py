"""E013: cross-sectional funding carry. Rules in prereg.md."""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data  # noqa: E402
_s = importlib.util.spec_from_file_location("e4", ROOT / "experiments" / "E004_crypto_funding_carry" / "run.py")
e4 = importlib.util.module_from_spec(_s); _s.loader.exec_module(e4)
COINS = "BTC ETH BNB XRP ADA LTC LINK BCH EOS TRX XLM ETC DOT DOGE SOL".split()


def nw(x, lags=10):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


C, F = {}, {}
for c in COINS:
    d = e4.load(c + "USDT")
    C[c] = 0.5 * (d["spot"].pct_change() - (d["perp"].pct_change() - d["F_bar"]))
    F[c] = d["F_bar"]
C = pd.DataFrame(C).sort_index(); F = pd.DataFrame(F).reindex(C.index)
avail = C.notna() & (C.notna().cumsum() >= 30)
tb = (data.fred("DTB3") / 100).reindex(C.index).ffill() / 365


def run(N, frac, weekly=False, cost=7.5):
    sig = F.rolling(N).mean().where(avail)
    sel = pd.DataFrame(False, index=C.index, columns=C.columns)
    for t in C.index:
        s = sig.loc[t].dropna()
        if len(s) < 3:
            continue
        k = max(1, int(np.floor(len(s) * frac)))
        sel.loc[t, s.nlargest(k).index] = True
    if weekly:
        mon = sel.index.dayofweek == 0
        sel = sel.where(pd.Series(mon, index=sel.index), np.nan).ffill().fillna(False).astype(bool)
    w = sel.div(sel.sum(axis=1).replace(0, np.nan), axis=0).fillna(0)
    held = w.shift(1).fillna(0)
    gross = (held * C.fillna(0)).sum(axis=1)  # C already = 0.5 spot + 0.5 perp legs (gross 1)
    turn = (w.diff().abs().sum(axis=1)).shift(1).fillna(0)  # legs are 0.5w each, sum = w change
    return gross - turn * cost / 1e4 / 1.0, turn


def stats(r):
    r = r.loc["2020-07-01":]
    eq = (1 + r).cumprod(); yrs = len(r) / 365
    ex = r - tb.reindex(r.index).fillna(0)
    return {"cagr": float(eq.iloc[-1] ** (1 / yrs) - 1), "excess_vs_tbill_ann": float(ex.mean() * 365),
            "sharpe": float(r.mean() / r.std() * np.sqrt(365)), "max_dd": float((eq / eq.cummax() - 1).min()),
            "by_year": {str(y): float((1 + g).prod() - 1) for y, g in r.groupby(r.index.year)}}


bench, _ = run(7, 1.0)
res = {"benchmark_all": stats(bench), "tbill_2022": float((1 + tb.loc["2022"]).prod() - 1)}
for k, (N, frac, wk) in {"V1": (7, 1 / 3, False), "V2": (3, 1 / 3, False), "V3": (7, 0.5, False), "V4": (7, 1 / 3, True)}.items():
    r, turn = run(N, frac, wk)
    d = (r - bench).loc["2020-07-01":]
    m, t = nw(d)
    res[k] = stats(r); res[k].update({"minus_bench_ann": m * 365, "minus_bench_t": t, "ann_turnover": float(turn.loc["2020-07-01":].sum() / 2.5)})
    print(k, json.dumps(res[k]), flush=True)
print("bench", json.dumps(res["benchmark_all"]), "tbill2022", res["tbill_2022"])
(ROOT / "results" / "E013.json").write_text(json.dumps(res, indent=1))
