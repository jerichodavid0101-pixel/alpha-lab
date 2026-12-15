"""E018: ex-dividend effects. Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402

ETFS = ["HYG", "LQD", "TLT", "PFF", "SPY", "VYM", "XLU"]
cost = 0.0004


def nw(x, lags=3):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


rows = []
for tk in ETFS:
    d = ev.discovery(data.yahoo(tk, "2002-01-01")).loc["2003":].copy()
    f = d.adjclose / d.close
    tr = d.adjclose.pct_change()
    mu = tr.rolling(250).mean().shift(7)
    jump = f.shift(1) / f
    ex = d.index[(jump < 1 - 1e-5).fillna(False).values]
    pos = {x: i for i, x in enumerate(d.index)}
    for e in ex:
        i = pos[e]
        if i < 260 or i + 5 >= len(d):
            continue
        D = d.close.iloc[i - 1] * (1 - jump.iloc[i])
        m = mu.iloc[i]
        if not np.isfinite(m):
            continue
        a = d.adjclose
        v1 = a.iloc[i - 1] / a.iloc[i - 6] - 1 - 5 * m
        v2 = a.iloc[i] / a.iloc[i - 1] - 1 - m
        v3 = a.iloc[i + 5] / a.iloc[i] - 1 - 5 * m
        v4 = d.close.iloc[i] / d.open.iloc[i] - 1 - m  # ex-day intraday, dividend not involved
        rows.append({"tk": tk, "date": e, "div_yield": D / d.close.iloc[i - 1], "V1": v1 - cost, "V2": v2 - cost,
                     "V3": v3 - cost, "V4": v4 - cost,
                     "drop_ratio": (d.close.iloc[i - 1] - d.open.iloc[i]) / D if D > 0 else np.nan})
E = pd.DataFrame(rows)
E["m"] = E.date.dt.to_period("M")
res = {"events": int(len(E)), "per_etf_events": E.tk.value_counts().to_dict(),
       "median_open_drop_ratio": float(E.drop_ratio.median())}
for k in ["V1", "V2", "V3", "V4"]:
    cm = E.groupby("m")[k].mean()
    mu_, t = nw(cm); m2, t2 = nw(cm.loc["2013":])
    per = E.groupby("tk")[k].mean() * 1e4
    res[k] = {"mean_net_bp": float(E[k].mean() * 1e4), "calendar_t": t, "t_2013_2022": t2,
              "per_etf_bp": per.round(2).to_dict(), "n_pos_etfs": int((per > 0).sum())}
    print(k, json.dumps(res[k]))
print("drop ratio median", res["median_open_drop_ratio"], "events", res["events"])
(ROOT / "results" / "E018.json").write_text(json.dumps(res, indent=1))
