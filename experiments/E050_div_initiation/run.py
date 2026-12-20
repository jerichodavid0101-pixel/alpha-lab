"""E050: dividend initiation drift (H053). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402

COST = 20 / 1e4


def nw(x, lags=3):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


p = pd.read_parquet(ROOT / "data" / "panels" / "us_monthly.parquet")
p = p[(p.date < ev.HOLDOUT_START)].copy()
p["dv"] = p.close * p.volume
p["rank"] = p.groupby("date")["dv"].rank(ascending=False)
p["ok"] = (p["rank"] <= 1000) & (p.close >= 5)
okm = p.pivot_table(index="date", columns="code", values="ok", aggfunc="last").fillna(False).astype(bool)
okm.index = okm.index.to_period("M")

spy = data.yahoo("SPY", "2005-01-01")["adjclose"]
spy = spy[spy.index < ev.HOLDOUT_START]
cal = spy.index
print("SPY first", cal[0].date())
rets, events, firsts = {}, [], []
for f in sorted((ROOT / "data" / "cache").glob("eodhd_full_*_US.parquet")):
    sym = f.stem[len("eodhd_full_"):-3]
    d = pd.read_parquet(f)
    d = d[(d.index < ev.HOLDOUT_START) & (d.close > 0) & (d.adjclose > 0)]
    if len(d) < 800:
        continue
    firsts.append(d.index[0])
    r = d.adjclose.pct_change().where(lambda x: x.abs() < 1.0)
    rets[sym] = r.reindex(cal)
    fac = d.adjclose / d.close
    jump = fac / fac.shift(-1)          # < 1 on the day before ex-date in back-adjusted factors
    # ex-date is the day after a factor step; follow E019 convention
    j = (fac.shift(-1) / fac).shift(1)  # factor ratio entering day t
    ex = d.index[((j > 1 + 1e-4) & (j < 1 / 0.85)).fillna(False).values]
    ex_all = d.index[((j > 1 + 1e-4) & (j < 1 / 0.85)).fillna(False).values]
    pos = {x: i for i, x in enumerate(d.index)}
    prev = None
    for e in ex_all:
        i = pos[e]
        if i >= 756 and (prev is None or (i - pos[prev]) >= 756):
            if pd.Timestamp("2006-01-01") <= e <= pd.Timestamp("2021-12-31"):
                m = (e.to_period("M") - 1)
                if m in okm.index and sym in okm.columns and okm.loc[m, sym]:
                    events.append({"sym": sym, "ex": e})
        prev = e
R = pd.DataFrame(rets)
E = pd.DataFrame(events)
print("tickers", R.shape[1], "events", len(E), "median first date", pd.Series(firsts).median().date())
spy_r = spy.pct_change()
# equal-weight eligible universe benchmark (point-in-time top-1000 filter applied monthly)
elig = okm.reindex(cal.to_period("M") - 1)
elig.index = cal
elig = elig.reindex(columns=R.columns).fillna(False).astype(bool)
ew = R.where(elig).mean(axis=1)


def portfolio(H, bench):
    W = pd.DataFrame(0.0, index=cal, columns=R.columns)
    entry_cost = pd.Series(0.0, index=cal)
    for _, e in E.iterrows():
        i = cal.searchsorted(e.ex) + 1                 # bought at close of ex+1, earns from ex+2
        if i + 1 >= len(cal):
            continue
        W.iloc[i + 1: i + 1 + H, W.columns.get_loc(e.sym)] += 1.0
        entry_cost.iloc[i + 1] += COST
    n = W.sum(axis=1)
    held = R.fillna(0).mul(W).sum(axis=1) / n.replace(0, np.nan)
    ex_r = held - bench - entry_cost / n.replace(0, np.nan)
    ex_r = ex_r[n > 0]
    mo = (1 + ex_r).groupby(ex_r.index.to_period("M")).prod() - 1
    m, t = nw(mo)
    return {"months": int(len(mo)), "avg_names": float(n[n > 0].mean()), "net_mean_pct_mo": m * 100, "nw_t": t,
            "ann_pct": float(((1 + mo).prod() ** (12 / len(mo)) - 1) * 100),
            "2006_2012": [nw(mo[:"2012"])[0] * 100, nw(mo[:"2012"])[1]],
            "2013_2022": [nw(mo["2013":])[0] * 100, nw(mo["2013":])[1]],
            "worst_month_pct": float(mo.min() * 100)}


res = {"n_events": int(len(E)), "events_per_year": E.ex.dt.year.value_counts().sort_index().to_dict()}
for k, (H, b) in {"V1": (252, spy_r), "V2": (126, spy_r), "V3": (63, spy_r), "V4": (252, ew)}.items():
    res[k] = portfolio(H, b)
    print(k, res[k])
res["events_per_year"] = {int(a): int(b) for a, b in res["events_per_year"].items()}
print(res["events_per_year"])
E.to_csv(ROOT / "results" / "E050_events.csv", index=False)
(ROOT / "results" / "E050.json").write_text(json.dumps(res, indent=1))
