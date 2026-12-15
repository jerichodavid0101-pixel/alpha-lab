"""E019: post-ex-dividend week on fresh ETFs. Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import requests
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402

ETFS = ["JNK", "EMB", "MUB", "BND", "AGG", "IEF", "DVY", "SDY", "SCHD", "HDV", "XLP", "XLRE", "VNQ", "BKLN"]


def nw(x, lags=3):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def inferred_exdates(d):
    f = d.adjclose / d.close
    jump = f.shift(1) / f
    return d.index[(jump < 1 - 1e-5).fillna(False).values], jump


# cross-check two tickers against EODHD dividend records (Yahoo events endpoint rate-limits)
check = {}
for tk in ["AGG", "XLP"]:
    try:
        j = data.eodhd_json(f"div/{tk}.US", **{"from": "2010-01-01", "to": "2022-12-31"})
        ys = set(pd.to_datetime([x["date"] for x in j]).date)
        d = ev.discovery(data.yahoo(tk, "2002-01-01")).loc["2010":]
        inf, _ = inferred_exdates(d); is_ = set(inf.date)
        check[tk] = {"eodhd_divs": len(ys), "inferred": len(is_), "overlap": len(ys & is_)}
    except Exception as e:
        check[tk] = f"check failed: {type(e).__name__}"
print("check", check)

rows = []
for tk in ETFS:
    d = ev.discovery(data.yahoo(tk, "2006-01-01")).loc["2007":].copy()
    tr = d.adjclose.pct_change(); mu = tr.rolling(250).mean().shift(1)
    ex, jump = inferred_exdates(d)
    pos = {x: i for i, x in enumerate(d.index)}
    for e in ex:
        i = pos[e]
        if i < 260 or i + 5 >= len(d) or not np.isfinite(mu.iloc[i]):
            continue
        ab = d.adjclose.iloc[i + 5] / d.adjclose.iloc[i] - 1 - 5 * mu.iloc[i]
        rows.append({"tk": tk, "date": e, "ab": ab})
E = pd.DataFrame(rows); E["m"] = E.date.dt.to_period("M")
cm = E.groupby("m").ab.mean()
m, t = nw(cm); m2, t2 = nw(cm.loc["2013":])
per = (E.groupby("tk").ab.mean() * 1e4).round(2)
res = {"check": check, "events": int(len(E)), "mean_abnormal_bp": float(E.ab.mean() * 1e4), "calendar_t": t,
       "t_2013_2022": t2, "per_etf_bp": per.to_dict(), "n_neg": int((per < 0).sum()),
       "short_net_per_event_bp": float(-E.ab.mean() * 1e4 - 4)}
print(json.dumps(res, indent=1))
(ROOT / "results" / "E019.json").write_text(json.dumps(res, indent=1))
