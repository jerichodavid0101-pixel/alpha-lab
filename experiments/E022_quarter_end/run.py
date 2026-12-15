"""E022: quarter-end window dressing / reversal (H010). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402

SECT = "XLB XLE XLF XLI XLK XLP XLU XLV XLY".split()
P = ev.discovery(data.yahoo_panel(SECT + ["SPY"], start="1998-12-01")).dropna(subset=["SPY"])
idx = P.index
me_pos = [idx.get_loc(d) for d in P.groupby(idx.to_period("M")).tail(1).index]
COST = 4 * 3e-4  # 4 units gross turnover per event at 3 bp


def nw(x, lags=2):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def ls(form, hold, winners_long):
    ok = form.notna() & hold.notna()
    form, hold = form[ok], hold[ok]
    if len(form) < 6:
        return np.nan
    o = form.sort_values()
    lo, hi = hold[o.index[:3]].mean(), hold[o.index[-3:]].mean()
    return (hi - lo if winners_long else lo - hi) - COST


rows = []
for k in range(3, len(me_pos) - 1):
    iL, i0 = me_pos[k], me_pos[k - 3]
    d = idx[iL]; q = d.month in (3, 6, 9, 12)
    if iL - 5 <= i0 or iL + 5 >= len(idx):
        continue
    a = ls(P.iloc[iL - 5][SECT] / P.iloc[i0][SECT] - 1, P.iloc[iL][SECT] / P.iloc[iL - 5][SECT] - 1, True)
    b = ls(P.iloc[iL][SECT] / P.iloc[i0][SECT] - 1, P.iloc[iL + 5][SECT] / P.iloc[iL][SECT] - 1, False)
    rows.append({"date": d, "qe": q, "A": a, "B": b})
E = pd.DataFrame(rows).set_index("date")

res = {}
for v, col in (("V1", "A"), ("V2", "B")):
    x = E.loc[E.qe, col].dropna(); pl = E.loc[~E.qe, col].dropna()
    m, t = nw(x); m2 = float(x.loc["2013":].mean())
    w = stats.ttest_ind(x, pl, equal_var=False)
    res[v] = {"events": len(x), "mean_bp": m * 1e4, "nw_t": t, "mean_2013_22_bp": m2 * 1e4,
              "placebo_mean_bp": float(pl.mean()) * 1e4, "placebo_t": nw(pl)[1],
              "diff_bp": float(x.mean() - pl.mean()) * 1e4, "diff_t": float(w.statistic),
              "hit_rate": float((x > 0).mean())}
    res[v]["pass"] = bool(m > 0 and t >= 2.0 and m2 > 0 and res[v]["diff_bp"] > 0 and res[v]["diff_t"] >= 1.5)

# V3: stocks, past-3m decile reversal, quarter-start months vs others
p = pd.read_parquet(ROOT / "data" / "panels" / "us_monthly.parquet")
p = p[p["date"] < ev.HOLDOUT_START]
px = p.pivot_table(index="date", columns="code", values="adjusted_close", aggfunc="last").sort_index()
cl = p.pivot_table(index="date", columns="code", values="close", aggfunc="last").reindex(px.index)
vol = p.pivot_table(index="date", columns="code", values="volume", aggfunc="last").reindex(px.index)
ret = px.pct_change(fill_method=None); ret = ret.where(ret.abs() <= 2.0)
r3 = px / px.shift(3) - 1; dv = cl * vol
out = []
for i in range(3, len(px.index) - 1):
    t0, t1 = px.index[i], px.index[i + 1]
    elig = (cl.loc[t0] >= 5) & dv.loc[t0].notna() & r3.loc[t0].notna() & ret.loc[t1].notna()
    u = dv.loc[t0][elig].nlargest(1000).index
    if len(u) < 200:
        continue
    s = r3.loc[t0, u]; dec = pd.qcut(s.rank(method="first"), 10, labels=False)
    nxt = ret.loc[t1, u]
    out.append({"date": t1, "qs": t1.month in (1, 4, 7, 10), "lmw": float(nxt[dec == 0].mean() - nxt[dec == 9].mean())})
S = pd.DataFrame(out).set_index("date")
w = stats.ttest_ind(S.lmw[S.qs], S.lmw[~S.qs], equal_var=False)
res["V3"] = {"months": len(S), "qs_mean_pct": float(S.lmw[S.qs].mean()) * 100, "other_mean_pct": float(S.lmw[~S.qs].mean()) * 100,
             "diff_pct": float(S.lmw[S.qs].mean() - S.lmw[~S.qs].mean()) * 100, "diff_t": float(w.statistic)}
res["H010_candidate"] = bool(res["V1"]["pass"] or res["V2"]["pass"])
print(json.dumps(res, indent=1))
(ROOT / "results" / "E022.json").write_text(json.dumps(res, indent=1))
