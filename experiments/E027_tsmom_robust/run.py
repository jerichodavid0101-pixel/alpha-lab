"""E027: robustness of cross-asset TSMOM (E026 V1 frozen). Tests in prereg.md."""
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

TB = (data.fred("DTB3") / 100).ffill()


def nw(x, lags=3):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def tsmom(A, cost, excess_already=False, start="2001-01-01", first="2002-07-31"):
    P = ev.discovery(data.yahoo_panel(A, start=start))
    A = [a for a in A if a in P.columns]
    R = P.pct_change(fill_method=None)
    me = P.groupby(P.index.to_period("M")).tail(1).index
    rows = []; prev = pd.Series(0.0, index=A)
    for i in range(12, len(me) - 1):
        a, b, a0 = me[i], me[i + 1], me[i - 12]
        ok = P.loc[a0, A].notna() & P.loc[a, A].notna() & P.loc[b, A].notna()
        av = [x for x in A if ok[x]]
        if a < pd.Timestamp(first) or len(av) < 3:
            continue
        cash_look = 0.0 if excess_already else float(TB.loc[a0:a].mean()) * ((a - a0).days / 360)
        sig = np.sign(P.loc[a, av] / P.loc[a0, av] - 1 - cash_look)
        vol = R.loc[:a, av].tail(60).std() * np.sqrt(252)
        w = sig * (0.10 / vol) / len(av)
        g = w.abs().sum()
        if g > 3:
            w = w * 3 / g
        w = w.reindex(A).fillna(0.0)
        rf = 0.0 if excess_already else float(TB.asof(a)) * ((b - a).days / 360)
        exc = (P.loc[b, A] / P.loc[a, A] - 1 - rf).fillna(0.0)
        turn = (w - prev).abs().sum(); prev = w
        rows.append({"date": b, "net": float((w * exc).sum() - turn * cost), "n": len(av)})
    return pd.DataFrame(rows).set_index("date")


ETF = "SPY EFA EEM TLT IEF GLD DBC UUP".split()
FUT = "ES=F NQ=F ZN=F ZB=F GC=F SI=F CL=F HG=F 6E=F 6J=F".split()
res = {}
base = tsmom(ETF, 3e-4)
m, t = nw(base.net); res["V1_replicate"] = {"mean_pct": m * 100, "nw_t": t, "months": len(base)}

f = tsmom(FUT, 2e-4, excess_already=True, start="2000-01-01", first="2001-01-31")
m, t = nw(f.net)
res["R1_futures"] = {"mean_pct": m * 100, "nw_t": t, "months": len(f), "start": str(f.index[0].date()),
                     "avg_n": float(f.n.mean()), "sharpe": float(f.net.mean() / f.net.std() * np.sqrt(12)),
                     "mean_2013_22_pct": float(f.net.loc["2013":].mean()) * 100}

c = tsmom(ETF, 10e-4); m, t = nw(c.net); res["R2_cost10"] = {"mean_pct": m * 100, "nw_t": t}

ix = base.index
crisis = ((ix >= "2008-09-01") & (ix <= "2009-06-30")) | ((ix >= "2020-02-01") & (ix <= "2020-06-30"))
m, t = nw(base.net[~crisis]); res["R3_ex_crisis"] = {"mean_pct": m * 100, "nw_t": t, "months": int((~crisis).sum())}

E = pd.read_csv(ROOT / "EXPERIMENTS.csv")
sh = pd.to_numeric(E.loc[~E.hyp_id.isin(["H012", "H032"]) & ~E.exp_id.str.endswith("H"), "primary_net_sharpe"], errors="coerce").dropna()
ev.TRADING_DAYS = 12
sr = float(base.net.mean() / base.net.std() * np.sqrt(12))
dsr = ev.deflated_sharpe(sr, len(base), 105, float(stats.skew(base.net)), float(stats.kurtosis(base.net, fisher=False)),
                         sr_trials_std_ann=float(sh.std()))
res["R4_deflated"] = {"sharpe": sr, "n_trials": 105, "trial_sharpe_std": float(sh.std()), "n_sharpes_used": int(len(sh)),
                      "dsr_prob": dsr}
res["pass"] = {"R1": res["R1_futures"]["mean_pct"] > 0 and res["R1_futures"]["nw_t"] >= 1.5,
               "R2": res["R2_cost10"]["mean_pct"] > 0 and res["R2_cost10"]["nw_t"] >= 1.5,
               "R3": res["R3_ex_crisis"]["mean_pct"] > 0 and res["R3_ex_crisis"]["nw_t"] >= 1.5,
               "R4": dsr >= 0.90}
print(json.dumps(res, indent=1))
(ROOT / "results" / "E027.json").write_text(json.dumps(res, indent=1))
