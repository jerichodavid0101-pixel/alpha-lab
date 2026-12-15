"""E011: intraday momentum into the close. Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402

CACHE = ROOT / "data" / "cache"


def minute_points(tk, start="2017-01", end="2022-12"):
    f = CACHE / f"massive_points_{tk}_{start}_{end}.parquet"
    if f.exists():
        return pd.read_parquet(f)
    rows = []
    for m in pd.period_range(start, end, freq="M"):
        a, b = m.start_time.strftime("%Y-%m-%d"), m.end_time.strftime("%Y-%m-%d")
        df = data.massive_aggs(tk, a, b, 1, "minute")
        if df.empty:
            continue
        df = df.between_time("09:30", "15:59")
        g = df.groupby(df.index.date)
        for d, x in g:
            t = x.index.strftime("%H:%M")
            def at(hm):
                s = x["close"][t == hm]
                return float(s.iloc[0]) if len(s) else np.nan
            rows.append({"date": pd.Timestamp(d), "p1000": at("09:59"), "p1530": at("15:29"), "close": at("15:59"),
                         "last_bar": t[-1]})
    out = pd.DataFrame(rows).set_index("date").sort_index()
    out.to_parquet(f)
    return out


def nw(x, lags=5):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def analyse(pts, cost=1.0):
    p = pts[pts.last_bar == "15:59"].dropna().copy()
    p["prev"] = p["close"].shift(1)
    p = p.dropna()
    r_day = p.p1530 / p.prev - 1; r_first = p.p1000 / p.prev - 1; r_last = p.close / p.p1530 - 1
    sd = r_day.rolling(60).std().shift(1)
    sigs = {"V1": np.sign(r_day), "V2": np.sign(r_first), "V3": np.sign(r_day).where(r_day.abs() > 0.01, 0.0),
            "V4": (r_day / sd).clip(-2, 2)}
    out = {"n_days": int(len(p))}
    for k, s in sigs.items():
        s = s.fillna(0)
        gross = s * r_last
        net = gross - s.abs() * 2 * cost / 1e4
        net = net[s.abs() > 0] if k == "V3" else net
        m, t = nw(net); mx, tx = nw(net[net.index.year != 2020])
        traded = (s.abs() > 0)
        be = float(gross.sum() / (2 * s.abs().sum()) * 1e4) if s.abs().sum() > 0 else np.nan
        full = (s * r_last - s.abs() * 2 * cost / 1e4)
        out[k] = {"mean_net_bp": m * 1e4, "nw_t": t, "ex2020_t": tx, "ex2020_mean_bp": mx * 1e4,
                  "sharpe_ann": float(full.mean() / full.std() * np.sqrt(252)), "breakeven_bp_per_side": be,
                  "days_traded": int(traded.sum()), "hit": float((gross[traded] > 0).mean()),
                  "by_year_bp": {str(y): float(g.mean() * 1e4) for y, g in net.groupby(net.index.year)}}
    out["corr_rday_rlast"] = float(np.corrcoef(r_day, r_last)[0, 1])
    return out


if __name__ == "__main__":
    res = {}
    for tk in ["SPY", "QQQ", "IWM"]:
        pts = minute_points(tk)
        res[tk] = analyse(pts)
        print(tk, json.dumps(res[tk]), flush=True)
    (ROOT / "results" / "E011.json").write_text(json.dumps(res, indent=1))
