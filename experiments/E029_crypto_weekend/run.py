"""E029: crypto weekend overreaction / Monday reversal (H027). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data  # noqa: E402

COST = 2 * 10e-4


def nw(x, lags=2):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def weeks(sym):
    c = data.binance_monthly("spot_1d", sym, "2017-08")["close"]
    c = c[c.index < "2023-01-01"]
    rows = []
    for mon in c.index[c.index.dayofweek == 0]:
        fri, sun = mon - pd.Timedelta(days=3), mon - pd.Timedelta(days=1)
        if fri in c.index and sun in c.index:
            rows.append({"date": mon, "W": c[sun] / c[fri] - 1, "M": c[mon] / c[sun] - 1})
    return pd.DataFrame(rows).set_index("date")


res = {}
b, e = weeks("BTCUSDT"), weeks("ETHUSDT")
for v, df, filt in (("V1", b, 0.0), ("V2", e, 0.0), ("V4", b, 0.05)):
    d = df[df.W.abs() > filt]
    g = -np.sign(d.W) * d.M; n = g - COST
    m, t = nw(n)
    res[v] = {"trades": len(d), "start": str(d.index[0].date()), "gross_mean_bp": float(g.mean()) * 1e4,
              "net_mean_bp": m * 1e4, "nw_t": t, "net_2021_22_bp": float(n.loc["2021":].mean()) * 1e4,
              "net_2017_20_bp": float(n.loc[:"2020"].mean()) * 1e4, "hit": float((g > 0).mean())}
f = sm.OLS(b.M, sm.add_constant(b.W)).fit(cov_type="HAC", cov_kwds={"maxlags": 2})
res["V3"] = {"slope": float(f.params["W"]), "t": float(f.tvalues["W"]), "weeks": len(b)}
res["reject"] = {"c1": res["V1"]["net_mean_bp"] <= 0 or res["V1"]["nw_t"] < 2.0, "c2": res["V1"]["net_2021_22_bp"] <= 0,
                 "c3": res["V2"]["gross_mean_bp"] <= 0, "c4": res["V3"]["slope"] >= 0 or res["V3"]["t"] > -2.0}
print(json.dumps(res, indent=1))
(ROOT / "results" / "E029.json").write_text(json.dumps(res, indent=1))
