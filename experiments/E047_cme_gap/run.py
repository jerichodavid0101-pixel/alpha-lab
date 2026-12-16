"""E047: bitcoin CME weekend gap fill (H049). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data  # noqa: E402

COST = 20 / 1e4


def nw(x, lags=4):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


k = data.binance_monthly("spot_1h", "BTCUSDT", "2017-12")
k = k[k.index < "2023-01-01"].sort_index()
print("first bar", k.index[0], "last", k.index[-1], "bars", len(k))
idx_utc = k.index.tz_localize("UTC")
ct = idx_utc.tz_convert("America/Chicago")
k = k.assign(ct=ct)
# bar ending Fri 16:00 CT = bar starting Fri 15:00 CT; reopen bar starts Sun 17:00 CT
fri = k[(k.ct.dt.dayofweek == 4) & (k.ct.dt.hour == 15)]
sun = k[(k.ct.dt.dayofweek == 6) & (k.ct.dt.hour == 17)]
rows = []
for t, r in sun.iterrows():
    prev_f = fri[fri.index < t]
    next_f = fri[fri.index > t]
    if prev_f.empty or next_f.empty:
        continue
    pf_t, pf = prev_f.index[-1], prev_f.close.iloc[-1]
    if (t - pf_t) > pd.Timedelta(days=3):
        continue
    nf_t = next_f.index[0]
    if (nf_t - t) > pd.Timedelta(days=6):
        continue
    ps = r.open
    win = k.loc[t:nf_t]
    p_end = win.close.iloc[-1]
    p24 = k.loc[t:t + pd.Timedelta(hours=23)].close.iloc[-1]
    g = ps / pf - 1
    touched = (win.low.min() <= pf) if g > 0 else (win.high.max() >= pf)
    # null touch: level at distance |g| on both sides (random direction proxy), used for small-gap weeks
    rows.append({"date": t, "g": g, "r_week": p_end / ps - 1, "r_24": p24 / ps - 1, "touched": bool(touched),
                 "hi": win.high.max() / ps - 1, "lo": win.low.min() / ps - 1})
df = pd.DataFrame(rows).set_index("date")
df = df[df.index >= "2018-01-01"]
print("weeks", len(df), df.index[0], df.index[-1])

res = {"weeks": int(len(df)), "first_week": str(df.index[0]), "last_week": str(df.index[-1])}
v1 = df[df.g.abs() >= 0.01]
s1 = -np.sign(v1.g) * v1.r_week - COST
m, t = nw(s1)
res["V1"] = {"trades": int(len(v1)), "net_mean_pct": m * 100, "nw_t": t, "hit": float((s1 > 0).mean()),
             "gross_mean_pct": float((-np.sign(v1.g) * v1.r_week).mean() * 100),
             "2018_2020": list(nw(s1.loc[:"2020"])), "2021_2022": list(nw(s1.loc["2021":])),
             "n_2018_2020": int(len(s1.loc[:"2020"])), "n_2021_2022": int(len(s1.loc["2021":]))}
X = sm.add_constant(df.g.values)
f = sm.OLS(df.r_week.values, X).fit(cov_type="HAC", cov_kwds={"maxlags": 4})
res["V2"] = {"slope": float(f.params[1]), "slope_t": float(f.tvalues[1])}
s3 = -np.sign(v1.g) * v1.r_24 - COST
res["V3"] = dict(zip(["net_mean_pct", "nw_t"], [nw(s3)[0] * 100, nw(s3)[1]]))
# V4: fill rate vs null. Null: weeks with |g| < 0.5%; for each V1 gap size d, share of null weeks whose
# price touched a level d away (either side, averaged) from the reopen by Friday.
small = df[df.g.abs() < 0.005]
null_rates = []
for d in v1.g.abs():
    null_rates.append(0.5 * ((small.lo <= -d).mean() + (small.hi >= d).mean()))
res["V4"] = {"fill_rate": float(v1.touched.mean()), "null_rate": float(np.mean(null_rates)),
             "n_null_weeks": int(len(small))}
for kk, vv in res.items():
    print(kk, vv)
(ROOT / "results" / "E047.json").write_text(json.dumps(res, indent=1))
