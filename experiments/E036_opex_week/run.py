"""E036: option-expiration week effect (H019). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402

TB = (data.fred("DTB3") / 100).ffill()


def third_fridays(y0, y1):
    out = []
    for m in pd.period_range(f"{y0}-01", f"{y1}-12", freq="M"):
        d = pd.Timestamp(m.year, m.month, 1)
        first_fri = d + pd.Timedelta(days=(4 - d.dayofweek) % 7)
        out.append(first_fri + pd.Timedelta(days=14))
    return out


TF = third_fridays(1993, 2022)
WEEK = {f: pd.date_range(f - pd.Timedelta(days=4), f) for f in TF}


def nw(x, lags=2):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def test(tkr, shift_weeks=0):
    px = ev.discovery(data.yahoo(tkr, "1993-01-01")["adjclose"].dropna())
    r = px.pct_change().dropna()
    days = set()
    for f, wk in WEEK.items():
        for d in wk:
            days.add(d + pd.Timedelta(days=7 * shift_weeks))
    dmy = pd.Series(r.index.isin(list(days)).astype(float), index=r.index)
    f = sm.OLS(r, sm.add_constant(dmy)).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
    r2, d2 = r.loc["2013":], dmy.loc["2013":]
    # strategy: per expiration week, excess return over the week
    wk = []
    for fr, rng in WEEK.items():
        rng = rng + pd.Timedelta(days=7 * shift_weeks)
        inw = r.index[(r.index >= rng[0]) & (r.index <= rng[-1])]
        if len(inw) == 0:
            continue
        rf = float(TB.asof(inw[0])) * 7 / 360
        wk.append((1 + r.loc[inw]).prod() - 1 - rf - 4e-4)
    m, t = nw(pd.Series(wk))
    return {"first_date": str(px.index[0].date()), "days_in": int(dmy.sum()), "in_mean_bp": float(r[dmy == 1].mean()) * 1e4,
            "out_mean_bp": float(r[dmy == 0].mean()) * 1e4, "diff_bp": float(f.params.iloc[1]) * 1e4, "diff_t": float(f.tvalues.iloc[1]),
            "diff_2013_22_bp": float(r2[d2 == 1].mean() - r2[d2 == 0].mean()) * 1e4,
            "strat_weeks": len(wk), "strat_net_bp_per_week": m * 1e4, "strat_t": t}


res = {"V1": test("SPY"), "V2": test("QQQ"), "V3": test("SPY", 1), "V4": test("IWM")}
r = res["V1"]
res["reject"] = {"c1": r["diff_t"] < 2.0, "c2": r["diff_2013_22_bp"] <= 0, "c3": res["V2"]["diff_bp"] <= 0, "c4": r["strat_t"] < 2.0}
print(json.dumps(res, indent=1))
(ROOT / "results" / "E036.json").write_text(json.dumps(res, indent=1))
