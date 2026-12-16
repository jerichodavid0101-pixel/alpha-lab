"""E040: VIX futures roll yield with term-structure timing (H042). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402

px = ev.discovery(data.yahoo("VIXY")["adjclose"].dropna())
spy = ev.discovery(data.yahoo("SPY")["adjclose"].dropna())
r = px.pct_change().dropna()
rs = spy.pct_change().reindex(r.index)
ratio = (data.fred("VIXCLS") / data.fred("VXVCLS")).reindex(r.index, method="ffill")
tb = (data.fred("DTB3") / 100).ffill().reindex(r.index, method="ffill") / 252


def nw(x, lags=5):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def run(th=1.0, size=1.0, always=False):
    sig = pd.Series(size if always else 0.0, index=r.index)
    if not always:
        sig = (ratio.shift(1) < th).astype(float) * size  # decided at prior close
    pos = -sig
    turn = pos.diff().abs().fillna(pos.abs())
    net = pos * r - turn * 5e-4 - sig * 0.03 / 252  # excess: short proceeds' interest offsets cash; borrow fee charged
    eq = (1 + net).cumprod()
    f = sm.OLS(net, sm.add_constant(rs - tb)).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
    m, t = nw(net)
    return {"days": len(net), "frac_short": float((sig > 0).mean()), "ann_mean_pct": m * 252 * 100, "nw_t": t,
            "mean_2013_22_ann_pct": float(net.loc["2013":].mean()) * 252 * 100,
            "sharpe": float(net.mean() / net.std() * np.sqrt(252)), "max_dd": float((eq / eq.cummax() - 1).min()),
            "worst_day_pct": float(net.min()) * 100, "worst_day": str(net.idxmin().date()),
            "alpha_t_vs_spy": float(f.tvalues["const"]), "beta_spy": float(f.params.iloc[1]),
            "by_year_pct": {int(y): round(float((1 + g).prod() - 1) * 100, 1) for y, g in net.groupby(net.index.year)}}


res = {"first_date": str(px.index[0].date()), "V1": run(1.0), "V2": run(always=True), "V3": run(0.9), "V4": run(1.0, 0.5)}
v = res["V1"]
res["reject"] = {"c1": v["nw_t"] < 2.0, "c2": v["mean_2013_22_ann_pct"] <= 0, "c3": v["sharpe"] < 0.5, "c4": v["max_dd"] < -0.60}
print(json.dumps(res, indent=1))
(ROOT / "results" / "E040.json").write_text(json.dumps(res, indent=1))
