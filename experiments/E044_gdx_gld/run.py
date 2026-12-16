"""E044: GDX/GLD spread mean reversion (H048). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402

P = ev.discovery(data.yahoo_panel(["GDX", "GLD", "SPY"], start="2004-01-01")).dropna()
first = {c: str(P[c].first_valid_index().date()) for c in P.columns}
L = np.log(P); R = P.pct_change()


def betas(two=False, win=252):
    out = []
    for i in range(win, len(P)):
        w = L.iloc[i - win:i + 1]
        if two:
            X = np.column_stack([np.ones(len(w)), w.GLD, w.SPY]); y = w.GDX.values
            c = np.linalg.lstsq(X, y, rcond=None)[0]; s = y - X @ c
            out.append((P.index[i], c[1], c[2], s[-1], s.mean(), s.std()))
        else:
            X = np.column_stack([np.ones(len(w)), w.GLD]); y = w.GDX.values
            c = np.linalg.lstsq(X, y, rcond=None)[0]; s = y - X @ c
            out.append((P.index[i], c[1], 0.0, s[-1], s.mean(), s.std()))
    d = pd.DataFrame(out, columns=["date", "b1", "b2", "s", "m", "sd"]).set_index("date")
    d["z"] = (d.s - d.m) / d.sd
    return d


def backtest(d, entry):
    pos = 0; days = 0; hb1 = hb2 = 0.0; daily = []; trades = []; cur = 0.0
    idx = d.index
    for i in range(len(idx) - 1):
        t, t1 = idx[i], idx[i + 1]
        z = d.z.iloc[i]
        cost = 0.0
        if pos == 0 and abs(z) > entry:
            pos = -int(np.sign(z)); hb1, hb2 = d.b1.iloc[i], d.b2.iloc[i]; days = 0; cur = 0.0
            cost = 3e-4 * (1 + abs(hb1) + abs(hb2))
        elif pos != 0 and (np.sign(z) == pos or z == 0 or days >= 60):
            cost = 3e-4 * (1 + abs(hb1) + abs(hb2)); cur -= cost
            trades.append((t, cur)); pos = 0; daily.append((t1, -cost)); continue
        if pos != 0:
            r = pos * (R.GDX[t1] - hb1 * R.GLD[t1] - hb2 * R.SPY[t1]) - cost
            cur += r; days += 1; daily.append((t1, r))
        else:
            daily.append((t1, 0.0))
    tr = pd.Series(dict(trades)); dl = pd.Series(dict(daily))
    return tr, dl


res = {"first_dates": first}
d1 = betas(); d2 = betas(two=True)
for v, (d, e) in {"V1": (d1, 2.0), "V2": (d1, 1.5), "V3": (d1, 2.5), "V4": (d2, 2.0)}.items():
    tr, dl = backtest(d, e)
    t = tr.mean() / (tr.std() / np.sqrt(len(tr))) if len(tr) > 2 else np.nan
    res[v] = {"trades": int(len(tr)), "net_mean_per_trade_pct": float(tr.mean()) * 100, "trade_t": float(t),
              "net_2013_22_pct": float(tr.loc["2013":].mean()) * 100, "hit": float((tr > 0).mean()),
              "daily_sharpe": float(dl.mean() / dl.std() * np.sqrt(252)), "frac_days_in": float((dl != 0).mean())}
r = res["V1"]
res["reject"] = {"c1": r["net_mean_per_trade_pct"] <= 0 or r["trade_t"] < 2.0, "c2": r["net_2013_22_pct"] <= 0,
                 "c3": r["trades"] < 30, "c4": r["daily_sharpe"] < 0.4}
print(json.dumps(res, indent=1))
(ROOT / "results" / "E044.json").write_text(json.dumps(res, indent=1))
