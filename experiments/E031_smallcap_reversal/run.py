"""E031: 1-month reversal vs momentum in less-liquid small caps (H029). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import evaluate as ev  # noqa: E402

p = pd.read_parquet(ROOT / "data" / "panels" / "us_monthly.parquet")
p = p[p["date"] < ev.HOLDOUT_START]
px = p.pivot_table(index="date", columns="code", values="adjusted_close", aggfunc="last").sort_index()
cl = p.pivot_table(index="date", columns="code", values="close", aggfunc="last").reindex(px.index)
vol = p.pivot_table(index="date", columns="code", values="volume", aggfunc="last").reindex(px.index)
ret = px.pct_change(fill_method=None); ret = ret.where(ret.abs() <= 2.0)
dv = cl * vol


def nw(x, lags=3):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def bt(signal, cost_bps):
    rows = []; pL, pS = set(), set()
    for i in range(12, len(px.index) - 1):
        t, t1 = px.index[i], px.index[i + 1]
        elig = (cl.loc[t] >= 5) & dv.loc[t].notna() & ret.loc[t].notna()
        ranked = dv.loc[t][elig].sort_values(ascending=False)
        u = ranked.iloc[1000:3000].index
        if signal == "rev":
            s = ret.loc[t, u]
        else:
            s = -((1 + ret.iloc[i - 11:i][u]).prod(min_count=11) - 1)
        s = s.dropna()
        if len(s) < 200:
            continue
        lo = set(s[s <= s.quantile(0.1)].index); hi = set(s[s >= s.quantile(0.9)].index)
        fwd = ret.loc[t1].fillna(0.0)  # delisted next month without a return: counted as 0 (conservative-neutral)
        rl, rs, ru = fwd.reindex(list(lo)).mean(), fwd.reindex(list(hi)).mean(), fwd.reindex(u).mean()
        tl = 1 - len(lo & pL) / len(lo) if pL else 1.0
        ts = 1 - len(hi & pS) / len(hi) if pS else 1.0
        c = cost_bps / 1e4
        rows.append({"date": t1, "ls": rl - rs - 2 * (tl + ts) * c, "long_only": rl - ru - 2 * tl * c, "n": len(s)})
        pL, pS = lo, hi
    return pd.DataFrame(rows).set_index("date")


def summ(x):
    m, t = nw(x)
    return {"months": int(len(x)), "start": str(x.index[0].date()), "mean_pct": m * 100, "nw_t": t,
            "mean_2013_22_pct": float(x.loc["2013":].mean()) * 100, "t_2013_22": nw(x.loc["2013":])[1],
            "sharpe": float(x.mean() / x.std() * np.sqrt(12)), "ex_jan_mean_pct": float(x[x.index.month != 1].mean()) * 100}


res = {}
v1 = bt("rev", 30); res["V1"] = summ(v1.ls); res["V1"]["median_universe"] = float(v1.n.median())
res["V2"] = summ(bt("rev", 50).ls)
res["V3"] = summ(bt("mom", 30).ls)
res["V4"] = summ(v1.long_only)
res["reject"] = {"c1": res["V1"]["nw_t"] < 2.0, "c2": res["V1"]["mean_2013_22_pct"] <= 0, "c3": res["V1"]["sharpe"] < 0.4,
                 "c4": res["V4"]["mean_pct"] <= 0}
print(json.dumps(res, indent=1))
(ROOT / "results" / "E031.json").write_text(json.dumps(res, indent=1))
