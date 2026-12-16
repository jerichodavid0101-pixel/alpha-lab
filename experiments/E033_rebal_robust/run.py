"""E033: robustness of month-end rebalancing reversal (H031). Tests in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402

PAIRS = {"P1": ("XIU.TO", "XBB.TO", 5e-4), "P2": ("ISF.L", "IGLT.L", 5e-4), "P3": ("EFA", "BWX", 2e-4), "P4": ("VTI", "BND", 2e-4)}


def nw(x, lags=2):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def events(eq, bd):
    e_ = data.yahoo(eq)["adjclose"].rename("e"); b_ = data.yahoo(bd)["adjclose"].rename("b")
    px = ev.discovery(pd.concat([e_, b_], axis=1).dropna())
    rows = []; months = list(px.groupby(px.index.to_period("M")))
    for (_, prev), (per, g) in zip(months[:-1], months[1:]):
        if len(g) < 6:
            continue
        p0, t0, L = prev.index[-1], g.index[-4], g.index[-1]
        D = (px.e[t0] / px.e[p0] - 1) - (px.b[t0] / px.b[p0] - 1)
        sp = (px.e[L] / px.e[t0] - 1) - (px.b[L] / px.b[t0] - 1)
        rows.append({"date": L, "D": D, "spread": sp, "s": -np.sign(D)})
    df = pd.DataFrame(rows).set_index("date")
    df["absD_med"] = df.D.abs().expanding().median().shift(1)
    return df


ev_all = {k: events(eq, bd) for k, (eq, bd, c) in PAIRS.items()}
res = {}
# R1 stacked regression
st = pd.concat([d.assign(pair=k) for k, d in ev_all.items()])
f = sm.OLS(st.spread, sm.add_constant(st.s)).fit(cov_type="HAC", cov_kwds={"maxlags": 2})
res["R1"] = {"const_bp": float(f.params["const"]) * 1e4, "const_t": float(f.tvalues["const"]),
             "sign_coef_bp": float(f.params["s"]) * 1e4, "sign_t": float(f.tvalues["s"]),
             "share_long_bonds": float((st.s > 0).mean()), "per_pair": {}}
for k, d in ev_all.items():
    g = sm.OLS(d.spread, sm.add_constant(d.s)).fit(cov_type="HAC", cov_kwds={"maxlags": 2})
    res["R1"]["per_pair"][k] = {"sign_coef_bp": float(g.params["s"]) * 1e4, "t": float(g.tvalues["s"]), "const_bp": float(g.params["const"]) * 1e4}


def pooled(cost_mult=None, mask=None):
    ser = {}
    for k, d in ev_all.items():
        c = PAIRS[k][2] if cost_mult is None else cost_mult
        net = d.s * d.spread - 4 * c
        ser[k] = net.groupby(net.index.to_period("M")).sum()
    p = pd.concat(ser, axis=1).mean(axis=1)
    if mask is not None:
        p = p[~mask(p.index)]
    return p


# R2 dose-response
hi, lo = [], []
for k, d in ev_all.items():
    net = d.s * d.spread - 4 * PAIRS[k][2]; ok = d.absD_med.notna()
    hi.append(net[ok & (d.D.abs() > d.absD_med)]); lo.append(net[ok & (d.D.abs() <= d.absD_med)])
H, Lo = pd.concat(hi), pd.concat(lo)
res["R2"] = {"high_absD_bp": float(H.mean()) * 1e4, "high_t": nw(H)[1], "low_absD_bp": float(Lo.mean()) * 1e4, "low_t": nw(Lo)[1],
             "n_high": len(H), "n_low": len(Lo)}


def crisis(ix):
    ts = ix.to_timestamp()
    return ((ts >= "2008-09-01") & (ts <= "2009-06-30")) | ((ts >= "2020-02-01") & (ts <= "2020-06-30"))


m, t = nw(pooled(mask=crisis)); res["R3_ex_crisis"] = {"mean_bp": m * 1e4, "nw_t": t}
m, t = nw(pooled(cost_mult=10e-4)); res["R4_cost10"] = {"mean_bp": m * 1e4, "nw_t": t}
m, t = nw(pooled()); res["base_pooled"] = {"mean_bp": m * 1e4, "nw_t": t}
res["pass"] = {"R1": res["R1"]["sign_coef_bp"] > 0 and res["R1"]["sign_t"] >= 2.0,
               "R2": res["R2"]["high_absD_bp"] > res["R2"]["low_absD_bp"],
               "R3": res["R3_ex_crisis"]["mean_bp"] > 0 and res["R3_ex_crisis"]["nw_t"] >= 2.0,
               "R4": res["R4_cost10"]["mean_bp"] > 0 and res["R4_cost10"]["nw_t"] >= 1.5}
print(json.dumps(res, indent=1))
(ROOT / "results" / "E033.json").write_text(json.dumps(res, indent=1))
