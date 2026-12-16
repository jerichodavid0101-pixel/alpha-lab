"""E048: tax-loss January reversal in liquid losers (H051). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import evaluate as ev  # noqa: E402

COST = 60 / 1e4
p = pd.read_parquet(ROOT / "data" / "panels" / "us_monthly.parquet")
p = p[p.date < ev.HOLDOUT_START]
px = p.pivot_table(index="date", columns="code", values="adjusted_close", aggfunc="last").sort_index()
cl = p.pivot_table(index="date", columns="code", values="close", aggfunc="last").reindex(px.index)
dv = cl * p.pivot_table(index="date", columns="code", values="volume", aggfunc="last").reindex(px.index)
print("panel", px.index[0].date(), px.index[-1].date(), px.shape)
ret = px.pct_change(fill_method=None).where(lambda x: x.abs() <= 2.0)
fwd = ret.shift(-1)
r12 = px / px.shift(12) - 1
base = (cl >= 5) & fwd.notna() & dv.notna() & r12.notna()
dec = dv.where(base).rank(axis=1, pct=True).mul(10).clip(upper=9.999).floordiv(1)


def month_ret(t, min_dec=2, max_dec=9):
    e = base.loc[t] & (dec.loc[t] >= min_dec) & (dec.loc[t] <= max_dec)
    f, d = fwd.loc[t].where(base.loc[t]), dec.loc[t]
    bmean = f.groupby(d).mean()
    x = r12.loc[t].where(e).dropna()
    if len(x) < 10:
        return np.nan, 0
    losers = x[x <= x.quantile(0.1)].index
    exc = (fwd.loc[t, losers] - d[losers].map(bmean)).dropna()
    return float(exc.mean()) - COST, int(len(exc))


res = {}
decs = [t for t in px.index if t.month == 12 and t.year >= 2000 and t < px.index[-1]]
for k, (lo, hi) in {"V1": (2, 9), "V2": (5, 9), "V4": (0, 9)}.items():
    rr = pd.Series({t.year + 1: month_ret(t, lo, hi)[0] for t in decs})
    nn = [month_ret(t, lo, hi)[1] for t in decs]
    tt = stats.ttest_1samp(rr.dropna(), 0)
    res[k] = {"years": int(rr.notna().sum()), "net_mean_pct": float(rr.mean() * 100), "t": float(tt.statistic),
              "hit": float((rr > 0).mean()), "avg_names": float(np.mean(nn)),
              "2001_2011_pct": float(rr.loc[:2011].mean() * 100), "2012_2022_pct": float(rr.loc[2012:].mean() * 100),
              "by_year_pct": {int(y): round(float(v) * 100, 2) for y, v in rr.items()}}
    if k == "V1":
        v1 = rr
pl = pd.Series({t: month_ret(t)[0] for t in px.index[12:-1] if t.month != 12})
w = stats.ttest_ind(v1.dropna(), pl.dropna(), equal_var=False)
res["V3_placebo"] = {"months": int(pl.notna().sum()), "net_mean_pct": float(pl.mean() * 100),
                     "t": float(stats.ttest_1samp(pl.dropna(), 0).statistic),
                     "V1_minus_placebo_pct": float((v1.mean() - pl.mean()) * 100), "welch_t": float(w.statistic)}
for kk, vv in res.items():
    print(kk, {a: b for a, b in vv.items() if a != "by_year_pct"})
print("V1 by year", res["V1"]["by_year_pct"])
(ROOT / "results" / "E048.json").write_text(json.dumps(res, indent=1))
