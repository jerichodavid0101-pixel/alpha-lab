"""E016: overnight vs intraday. Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402


def nw(x, lags=5):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def st(r):
    eq = (1 + r).cumprod(); yrs = len(r) / 252
    return {"cagr": float(eq.iloc[-1] ** (1 / yrs) - 1), "vol": float(r.std() * np.sqrt(252)),
            "sharpe": float(r.mean() / r.std() * np.sqrt(252)), "max_dd": float((eq / eq.cummax() - 1).min())}


res = {}
for tk in ["SPY", "QQQ", "IWM", "EFA"]:
    d = ev.discovery(data.yahoo(tk, "1993-01-01")).copy()
    f = d.adjclose / d.close
    ao = d.open * f
    on = ao / d.adjclose.shift(1) - 1; intra = d.adjclose / ao - 1; cc = d.adjclose.pct_change()
    ok = (d.open > 0) & on.notna() & (on.abs() < 0.25) & (intra.abs() < 0.25)
    on, intra, cc = on[ok], intra[ok], cc[ok]
    nxt_wd = pd.Series(d.index, index=d.index).shift(-1)  # not used
    prev_dow = pd.Series(on.index.dayofweek, index=on.index)
    out = {"buy_hold": st(cc)}
    vs = {"V1": on, "V2": on.where(prev_dow != 0, 0.0), "V3": intra, "V4": on.where(cc.shift(1) < 0, 0.0)}
    for k, r in vs.items():
        traded = (r != 0) | (k in ["V1", "V3"])
        for c in [1.0, 2.0]:
            net = r - np.where(traded, 2 * c / 1e4, 0)
            net = pd.Series(net, index=r.index)
            o = st(net); m2, t2 = nw(net.loc["2013":])
            o.update({"mean_2013_2022_bp": m2 * 1e4, "t_2013_2022": t2,
                      "gross_mean_bp": float(r[traded].mean() * 1e4)})
            if c == 1.0:
                o["breakeven_bp_per_side"] = float(r[traded].mean() / 2 * 1e4)
            out[f"{k}_c{int(c)}"] = o
    res[tk] = out
    print(tk, "BH", json.dumps(out["buy_hold"]))
    for k in ["V1", "V2", "V3", "V4"]:
        print("  ", k, json.dumps(out[f"{k}_c1"]))
(ROOT / "results" / "E016.json").write_text(json.dumps(res, indent=1))
