"""E035: crypto pre-funding-hour pressure (H013). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data  # noqa: E402


def nw(x, lags=5):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def build(sym):
    k = data.binance_monthly("spot_1h", sym, "2020-01")
    k = k[k.index < "2023-01-01"]
    r = (k["close"] / k["open"] - 1).rename("r")  # return within the hour starting at the index time
    fu = data.binance_monthly("funding", sym, "2019-12")["last_funding_rate"]
    fu.index = fu.index.tz_localize(None)
    fu = fu.sort_index()
    f_known = fu.reindex(r.index, method="ffill")  # last settled rate at the hour start
    df = pd.DataFrame({"r": r, "f": f_known}).dropna()
    df = df[df.index.hour.isin([23, 7, 15])]
    df["g"] = -np.sign(df.f) * df.r
    return df, str(k.index[0])


res = {}
b, b0 = build("BTCUSDT"); e, e0 = build("ETHUSDT")
for v, d, filt in (("V1", b, 0.0), ("V2", e, 0.0), ("V4", b, 3e-4)):
    x = d[d.f.abs() > filt]
    m, t = nw(x.g)
    res[v] = {"trades": len(x), "gross_bp": m * 1e4, "gross_t": t, "net_bp": m * 1e4 - 8,
              "share_f_pos": float((x.f > 0).mean()), "gross_2022_bp": float(x.g.loc["2022"].mean()) * 1e4}
f = sm.OLS(b.r, sm.add_constant(b.f)).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
res["V3"] = {"slope": float(f.params["f"]), "t": float(f.tvalues["f"])}
res["first_hour"] = {"BTC": b0, "ETH": e0}
res["reject"] = {"c1": res["V1"]["gross_bp"] <= 0 or res["V1"]["gross_t"] < 2.0, "c2": res["V1"]["net_bp"] <= 0,
                 "c3": res["V2"]["gross_bp"] <= 0, "c4": res["V3"]["slope"] >= 0}
print(json.dumps(res, indent=1))
(ROOT / "results" / "E035.json").write_text(json.dumps(res, indent=1))
