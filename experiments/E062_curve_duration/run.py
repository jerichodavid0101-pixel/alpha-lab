"""E062: yield-curve slope duration timing (H069). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402

slope = data.fred("T10Y2Y").dropna()
tb = data.fred("DTB3").dropna()
print("T10Y2Y first", slope.index[0].date(), "DTB3 first", tb.index[0].date())
sm_ = slope[slope.index < ev.HOLDOUT_START].resample("ME").last()
tbm = tb[tb.index < ev.HOLDOUT_START].resample("ME").last() / 100 / 12
B = {}
for t in ["VUSTX", "VFITX", "TLT"]:
    d = data.yahoo(t, "1980-01-01")["adjclose"]
    d = d[d.index < ev.HOLDOUT_START]
    print(t, "first", d.index[0].date())
    B[t] = d.resample("ME").last().pct_change()
B = pd.DataFrame(B)
ex = B.sub(tbm.shift(1), axis=0)            # month t+1 return minus T-bill known at t
df = pd.concat([sm_.rename("slope"), ex.shift(-1).add_prefix("nx_")], axis=1).dropna(subset=["slope"])


def reg(y, x):
    ok = y.notna() & x.notna()
    f = sm.OLS(y[ok].values, sm.add_constant(x[ok].values)).fit(cov_type="HAC", cov_kwds={"maxlags": 6})
    return {"n": int(ok.sum()), "coef_pct_per_pt": float(f.params[1] * 100), "t": float(f.tvalues[1]),
            "first": str(y[ok].index[0].date())}


res = {}
d = df.loc["1987-01":]
res["V1"] = reg(d.nx_VUSTX, d.slope)
res["V1"]["2006_2022"] = reg(d.loc["2006":].nx_VUSTX, d.loc["2006":].slope)
res["V1"]["1987_2005"] = reg(d.loc[:"2005"].nx_VUSTX, d.loc[:"2005"].slope)
res["V3"] = reg(d.nx_VFITX, d.slope)
d4 = df.loc["2002-08":]
res["V4"] = reg(d4.nx_TLT, d4.slope)
med = sm_.expanding(min_periods=60).median()
on = (sm_ > med).astype(float)
sw = on.diff().abs().fillna(0)
timed = (on * ex["VUSTX"].shift(-1) - sw * 5e-4).loc["1987-01":].dropna()
bh = ex["VUSTX"].shift(-1).loc["1987-01":].dropna()
timed, bh = timed.loc[bh.index.intersection(timed.index)], bh.loc[bh.index.intersection(timed.index)]
sh = lambda x: float(x.mean() / x.std() * np.sqrt(12))
res["V2"] = {"months": int(len(timed)), "timed_sharpe": sh(timed), "buyhold_sharpe": sh(bh),
             "diff": sh(timed) - sh(bh), "time_in_market": float(on.loc["1987-01":].mean()),
             "timed_ann_excess_pct": float(timed.mean() * 1200), "bh_ann_excess_pct": float(bh.mean() * 1200),
             "switches": int(sw.loc["1987-01":].sum())}
for k, v in res.items():
    print(k, v)
(ROOT / "results" / "E062.json").write_text(json.dumps(res, indent=1))
