"""E021: robustness of sector BAB (E020 V1 rules frozen). Tests in prereg.md."""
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


def nw(x, lags=3):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def bab(sect, mkt, start, cost=3e-4, k_n=3, win=252, extra=()):
    P = ev.discovery(data.yahoo_panel(sect + [mkt] + list(extra), start=start))
    R = P.pct_change(); me = P.groupby(P.index.to_period("M")).tail(1).index
    rows = []; prev = pd.Series(0.0, index=sect)
    for a, b in zip(me[:-1], me[1:]):
        hist = R.loc[:a, sect + [mkt]].tail(win).dropna()
        if len(hist) < 200:
            continue
        beta = hist[sect].apply(lambda c: c.cov(hist[mkt])) / hist[mkt].var()
        o = beta.sort_values(); wl = pd.Series(0.0, index=sect); ws = wl.copy()
        wl[o.index[:k_n]] = 1 / k_n; ws[o.index[-k_n:]] = 1 / k_n
        w = wl / (wl * beta).sum() - ws / (ws * beta).sum()
        rf = float(TB.asof(a)) * ((b - a).days / 360)
        exc = P.loc[b, sect] / P.loc[a, sect] - 1 - rf
        turn = (w - prev).abs().sum(); prev = w
        row = {"date": b, "net": float((w * exc).sum() - turn * cost), "mkt": P.loc[b, mkt] / P.loc[a, mkt] - 1 - rf,
               "long_leg": list(o.index[:k_n])}
        for x in extra:
            row[x] = P.loc[b, x] / P.loc[a, x] - 1 - rf
        rows.append(row)
    return pd.DataFrame(rows).set_index("date")


SPDR = "XLB XLE XLF XLI XLK XLP XLU XLV XLY".split()
VAN = "VAW VDE VFH VIS VGT VDC VPU VHT VCR".split()
res = {}
base = bab(SPDR, "SPY", "1998-12-01", extra=("TLT",))
m, t = nw(base.net); res["V1_replicate"] = {"mean_pct": m * 100, "nw_t": t, "months": len(base)}

d = base.loc["2002-09":].dropna(subset=["TLT"])
f = sm.OLS(d.net, sm.add_constant(d[["mkt", "TLT"]])).fit(cov_type="HAC", cov_kwds={"maxlags": 3})
res["R1_duration"] = {"alpha_pct": float(f.params["const"]) * 100, "alpha_t": float(f.tvalues["const"]),
                      "b_spy": float(f.params["mkt"]), "b_tlt": float(f.params["TLT"]), "t_tlt": float(f.tvalues["TLT"]),
                      "months": len(d)}

r2 = bab(SPDR, "SPY", "1998-12-01", cost=10e-4)
m, t = nw(r2.net); res["R2_cost10"] = {"mean_pct": m * 100, "nw_t": t}

crisis = ((base.index >= "2008-09-01") & (base.index <= "2009-06-30")) | ((base.index >= "2020-02-01") & (base.index <= "2020-06-30"))
m, t = nw(base.net[~crisis]); res["R3_ex_crisis"] = {"mean_pct": m * 100, "nw_t": t, "months": int((~crisis).sum())}

try:
    v = bab(VAN, "VTI", "2004-01-01"); mk = "VTI"
except Exception as e:  # fallback per prereg
    print("VTI failed:", e); v = bab(VAN, "SPY", "2004-01-01"); mk = "SPY"
m, t = nw(v.net); res["R4_vanguard"] = {"mean_pct": m * 100, "nw_t": t, "months": len(v), "market": mk}

lc = pd.Series([x for L in base.long_leg for x in L]).value_counts(normalize=True)
res["long_leg_freq"] = {k: round(float(x) * 3, 3) for k, x in lc.items()}
res["pass"] = {"R1": res["R1_duration"]["alpha_pct"] > 0 and res["R1_duration"]["alpha_t"] >= 1.5,
               "R2": res["R2_cost10"]["mean_pct"] > 0 and res["R2_cost10"]["nw_t"] >= 1.5,
               "R3": res["R3_ex_crisis"]["mean_pct"] > 0 and res["R3_ex_crisis"]["nw_t"] >= 1.5,
               "R4": res["R4_vanguard"]["mean_pct"] > 0 and res["R4_vanguard"]["nw_t"] >= 1.0}
print(json.dumps(res, indent=1))
(ROOT / "results" / "E021.json").write_text(json.dumps(res, indent=1))
