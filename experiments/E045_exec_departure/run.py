"""E045: drift after stand-alone 5.02 8-Ks (H045). Rules in prereg.md."""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402


def nw(x, lags=3):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def clustered_t(x, groups):
    g = pd.DataFrame({"x": x, "g": groups}).dropna()
    f = sm.OLS(g.x.values, np.ones(len(g))).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(g.g)[0]})
    return float(f.params[0]), float(f.tvalues[0])


p = pd.read_parquet(ROOT / "data" / "panels" / "us_monthly.parquet")
p = p[(p.date < ev.HOLDOUT_START) & (p.close >= 5)].copy()
p["dv"] = p.close * p.volume
p["rank"] = p.groupby("date")["dv"].rank(ascending=False)
rk = p.pivot_table(index="date", columns="code", values="rank", aggfunc="last")
me = pd.Series(rk.index, index=rk.index.to_period("M"))

F = pd.read_parquet(ROOT / "data" / "panels" / "sec_8k_all_items.parquet")
F["acc"] = pd.to_datetime(F.acceptanceDateTime, utc=True, errors="coerce").dt.tz_convert("America/New_York")
F = F.dropna(subset=["acc"])
F = F[(F.acc >= pd.Timestamp("2006-01-01", tz="America/New_York")) & (F.acc <= pd.Timestamp("2022-09-30", tz="America/New_York"))]
spy = data.yahoo("SPY", "2005-01-01")["adjclose"]
cal = spy.index


def day0(ts):
    d = pd.Timestamp(ts.date()); i = cal.searchsorted(d)
    if i < len(cal) and cal[i] == d and ts.hour * 60 + ts.minute >= 16 * 60:
        i += 1
    return i


F["i0"] = [day0(t) for t in F.acc]
F["items"] = F["items"].fillna("")
OK = {"5.02", "7.01", "8.01", "9.01"}
F["itemset"] = F["items"].apply(lambda s: set(x.strip() for x in s.split(",") if x.strip()))
conf = F[F["items"].str.contains("2.02|5.07")][["sym", "i0"]]
E = F[(F.form == "8-K") & F.itemset.apply(lambda s: "5.02" in s and s <= OK)].copy()
# drop events within 5 trading days of an earnings (2.02) or shareholder-vote (5.07) filing
cf = conf.groupby("sym").i0.apply(lambda x: np.sort(x.values)).to_dict()
E = E[[not (s in cf and np.any(np.abs(cf[s] - i) <= 5)) for s, i in zip(E.sym, E.i0)]]
E = E.sort_values("i0")
keep, last = [], {}
for r in E.itertuples():
    if r.sym in last and r.i0 - last[r.sym] < 20:
        continue
    keep.append(r.Index); last[r.sym] = r.i0
E = E.loc[keep]
E = E[E.i0 + 62 < len(cal)]
E["d0"] = cal[E.i0.values]
pm = (E.d0.dt.to_period("M") - 1).map(me)
E["rank"] = [rk.at[d, s] if (pd.notna(d) and s in rk.columns) else np.nan for d, s in zip(pm, E.sym)]
E = E[E["rank"] <= 1000]
print("events", len(E), "tickers", E.sym.nunique(), flush=True)


def fetch(sym):
    try:
        return sym, data.eodhd_eod(f"{sym}.US", "2005-06-01")["adjclose"]
    except Exception:
        return sym, None


with ThreadPoolExecutor(8) as exe:
    prices = dict(exe.map(fetch, sorted(E.sym.unique())))
rows = []
for r in E.itertuples():
    px = prices.get(r.sym)
    if px is None:
        continue
    idx = [cal[r.i0 - 1], cal[r.i0], cal[r.i0 + 20], cal[r.i0 + 60]]
    a = px.reindex(idx).values; b = spy.reindex(idx).values
    if np.isnan(a).any() or (a <= 0).any():
        continue
    d0 = a[1] / a[0] - b[1] / b[0]; c20 = a[2] / a[1] - b[2] / b[1]; c60 = a[3] / a[1] - b[3] / b[1]
    if abs(d0) > 1 or abs(c60) > 3:
        continue
    rows.append({"sym": r.sym, "d0": r.d0, "ar0": d0, "car20": c20, "car60": c60})
D = pd.DataFrame(rows); D["m"] = D.d0.dt.to_period("M")
res = {"events_priced": int(len(D)), "tickers": int(D.sym.nunique()), "day0_mean_pct": float(D.ar0.mean()) * 100,
       "day0_t": clustered_t(D.ar0, D.m)[1]}
m, t = clustered_t(D.car20, D.m); m2, t2 = clustered_t(D.car20[D.d0 >= "2013-01-01"], D.m[D.d0 >= "2013-01-01"])
res["V1"] = {"car20_pct": m * 100, "t": t, "car20_2013_22_pct": m2 * 100, "t_2013_22": t2,
             "car20_2006_12_pct": float(D.car20[D.d0 < "2013-01-01"].mean()) * 100}
neg = D[D.ar0 < -0.02]; m, t = clustered_t(neg.car20, neg.m)
res["V2"] = {"events": int(len(neg)), "car20_pct": m * 100, "t": t}
short = (-D.car20 - 0.004).groupby(D.m).mean()  # calendar-month average of 20-day short-hedged trades
m, t = nw(short); res["V3"] = {"months": int(len(short)), "net_mean_per_trade_pct": m * 100, "nw_t": t,
                               "note": "approximation: event-month average of 20-day trades, not daily calendar-time"}
m, t = clustered_t(D.car60, D.m); res["V4"] = {"car60_pct": m * 100, "t": t}
r = res["V1"]
res["reject"] = {"c1": r["car20_pct"] >= 0 or r["t"] > -2.0, "c2": r["car20_2013_22_pct"] >= 0,
                 "c3": res["V3"]["net_mean_per_trade_pct"] <= 0 or res["V3"]["nw_t"] < 2.0, "c4": res["day0_mean_pct"] >= 0}
print(json.dumps(res, indent=1))
(ROOT / "results" / "E045.json").write_text(json.dumps(res, indent=1))
