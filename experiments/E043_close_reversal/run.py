"""E043: last-30-minute move reversal overnight (H046). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data  # noqa: E402

CACHE = ROOT / "data" / "cache"


def nw(x, lags=5):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def trades(tk, big=False):
    f = CACHE / f"massive_points_{tk}_2017-01_2022-12.parquet"
    p = pd.read_parquet(f)
    p = p[p.last_bar == "15:59"].dropna().sort_index()
    y = data.yahoo(tk, "2016-12-01")
    ratio = (y["adjclose"] / y["close"])
    exdiv = set(ratio.index[ratio.pct_change().abs() > 1e-4])  # adjustment factor changes on ex-dates
    r30 = p.close / p.p1530 - 1
    nxt = p.p1000.shift(-1) / p.close - 1
    nxt_date = pd.Series(p.index, index=p.index).shift(-1)
    df = pd.DataFrame({"r30": r30, "nxt": nxt, "nd": nxt_date}).dropna()
    df = df[~df.nd.isin(exdiv)]
    s = -np.sign(df.r30)
    if big:
        sd = df.r30.rolling(60).std().shift(1)
        s = s.where(df.r30.abs() > 2 * sd, 0.0)
    g = (s * df.nxt)[s != 0]
    return g, len(df), int(len(set(exdiv) & set(df.index)))


res = {}
for v, (tk, big) in {"V1": ("SPY", False), "V2": ("QQQ", False), "V3": ("IWM", False), "V4": ("SPY", True)}.items():
    g, n, _ = trades(tk, big)
    net = g - 2e-4
    m, t = nw(net)
    res[v] = {"trades": int(len(g)), "first": str(g.index[0].date()), "gross_bp": float(g.mean()) * 1e4, "net_bp": m * 1e4, "nw_t": t,
              "net_2021_22_bp": float(net.loc["2021":].mean()) * 1e4, "hit": float((g > 0).mean())}
r = res["V1"]
res["reject"] = {"c1": r["net_bp"] <= 0 or r["nw_t"] < 2.0, "c2": r["net_2021_22_bp"] <= 0,
                 "c3": sum(res[k]["net_bp"] > 0 for k in ("V1", "V2", "V3")) < 2, "c4": r["gross_bp"] < 3}
print(json.dumps(res, indent=1))
(ROOT / "results" / "E043.json").write_text(json.dumps(res, indent=1))
