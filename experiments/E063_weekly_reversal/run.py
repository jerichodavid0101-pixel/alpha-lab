"""E063: weekly reversal in point-in-time top-500 stocks (H067). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402


def nw(x, lags=4):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


p = pd.read_parquet(ROOT / "data" / "panels" / "us_monthly.parquet")
p = p[(p.date < ev.HOLDOUT_START) & (p.close >= 5)].copy()
p["dv"] = p.close * p.volume
p["rank"] = p.groupby("date")["dv"].rank(ascending=False)
top = p[p["rank"] <= 500].groupby(p.date.dt.to_period("M")).code.apply(set).to_dict()

spy = data.yahoo("SPY", "2005-01-01")["adjclose"]
cal = spy.index[(spy.index >= "2005-06-01") & (spy.index < ev.HOLDOUT_START)]
px = {}
for f in sorted((ROOT / "data" / "cache").glob("eodhd_full_*_US.parquet")):
    sym = f.stem[len("eodhd_full_"):-3]
    d = pd.read_parquet(f, columns=["adjclose"])["adjclose"]
    d = d[(d.index >= "2005-06-01") & (d.index < ev.HOLDOUT_START) & (d > 0)]
    if len(d) > 100:
        px[sym] = d
P = pd.DataFrame(px).reindex(cal)
print("tickers", P.shape[1])
fri = cal[cal.to_series().dt.dayofweek == 4]
mon = cal[cal.to_series().dt.dayofweek == 0]
fri = fri[fri >= "2006-01-01"]
cov = []
rows = {k: [] for k in ["V1", "V2", "V3", "V4"]}
prevw = {k: (set(), set()) for k in rows}
for i in range(1, len(fri) - 1):
    t0, t, t1 = fri[i - 1], fri[i], fri[i + 1]
    m = (t.to_period("M") - 1)
    U = top.get(m)
    if not U:
        continue
    have = [s for s in U if s in P.columns]
    cov.append(len(have) / len(U))
    a, b, c = P.loc[t0, have], P.loc[t, have], P.loc[t1, have]
    ok = a.notna() & b.notna() & c.notna()
    r0 = (b / a - 1)[ok]; r1 = (c / b - 1)[ok]
    clean = (r0.abs() <= 1) & (r1.abs() <= 1)          # weekly moves > 100% treated as data errors (deviation)
    r0, r1 = r0[clean], r1[clean]
    if len(r0) < 100:
        continue
    # Monday entry for V3
    mn = mon[(mon > t) & (mon < t1)]
    r1m = None
    if len(mn):
        pm = P.loc[mn[0], have][ok]
        r1m = (c[ok] / pm - 1).reindex(r0.index)
        r1m = r1m[r1m.abs() <= 1]
    for k, (qq, cost) in {"V1": (0.1, 5), "V2": (0.1, 10), "V3": (0.1, 5), "V4": (0.2, 5)}.items():
        lo, hi = r0.quantile(qq), r0.quantile(1 - qq)
        L, S = set(r0.index[r0 <= lo]), set(r0.index[r0 >= hi])
        rr = r1m if k == "V3" else r1
        if rr is None:
            continue
        rr = rr.dropna(); ew = rr.mean()
        gl = rr.reindex(list(L)).mean() - ew; gs = rr.reindex(list(S)).mean() - ew
        pL, pS = prevw[k]
        turn = len(L ^ pL) / max(len(L), 1) + len(S ^ pS) / max(len(S), 1)
        prevw[k] = (L, S)
        rows[k].append({"date": t, "gross": gl - gs, "net": gl - gs - turn * cost / 1e4, "turn": turn, "n": len(L)})
res = {"coverage_top500_avg": float(np.mean(cov))}
for k, rl in rows.items():
    D = pd.DataFrame(rl).set_index("date")
    m, tt = nw(D.net)
    res[k] = {"weeks": int(len(D)), "first": str(D.index[0].date()), "names_leg": float(D.n.mean()),
              "net_mean_bp": m * 1e4, "nw_t": tt, "gross_mean_bp": float(D.gross.mean() * 1e4),
              "avg_turnover": float(D.turn.mean()), "net_sharpe": float(D.net.mean() / D.net.std() * np.sqrt(52)),
              "2006_2012": [nw(D.net.loc[:"2012"])[0] * 1e4, nw(D.net.loc[:"2012"])[1]],
              "2013_2022": [nw(D.net.loc["2013":])[0] * 1e4, nw(D.net.loc["2013":])[1]],
              "breakeven_bp_side": float(D.gross.mean() / D.turn.mean() * 1e4)}
    print(k, res[k])
print("coverage", res["coverage_top500_avg"])
(ROOT / "results" / "E063.json").write_text(json.dumps(res, indent=1))
