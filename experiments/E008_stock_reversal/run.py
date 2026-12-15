"""E008: one-month cross-sectional reversal in liquid US stocks. Rules frozen in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import evaluate as ev  # noqa: E402


def load_panel():
    p = pd.read_parquet(ROOT / "data" / "panels" / "us_monthly.parquet")
    p = p[p["date"] < ev.HOLDOUT_START]
    px = p.pivot_table(index="date", columns="code", values="adjusted_close", aggfunc="last").sort_index()
    cl = p.pivot_table(index="date", columns="code", values="close", aggfunc="last").reindex(px.index)
    vol = p.pivot_table(index="date", columns="code", values="volume", aggfunc="last").reindex(px.index)
    ret = px.pct_change(fill_method=None)
    ret = ret.where(ret.abs() <= 2.0)
    return ret, cl, cl * vol


def nw(x, lags=3):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def backtest(ret, cl, dv, top=1000, q=10, signal="rev", cost_bps=10.0):
    dates = ret.index
    longs, shorts, univ_ret = {}, {}, {}
    prevL, prevS = set(), set()
    rows = []
    for i in range(12, len(dates) - 1):
        t, t1 = dates[i], dates[i + 1]
        elig = (cl.loc[t] >= 5) & dv.loc[t].notna() & ret.loc[t].notna()
        u = dv.loc[t][elig].nlargest(top).index
        if signal == "rev":
            s = ret.loc[t, u]
        else:  # 12-1 momentum: return from t-12 to t-1
            g = (1 + ret.iloc[i - 11:i][u]).prod(min_count=11) - 1
            s = -g  # rank so that low score = long, consistent with rev code below
        s = s.dropna()
        if len(s) < q * 10:
            continue
        lo = set(s[s <= s.quantile(1 / q)].index); hi = set(s[s >= s.quantile(1 - 1 / q)].index)
        fwd = ret.loc[t1]
        rl = fwd.reindex(list(lo)).mean(); rs = fwd.reindex(list(hi)).mean(); ru = fwd.reindex(u).mean()
        # turnover per leg: fraction of names replaced (equal weight), both sides of trade
        tl = 1 - len(lo & prevL) / max(len(lo), 1) if prevL else 1.0
        ts = 1 - len(hi & prevS) / max(len(hi), 1) if prevS else 1.0
        cost = (2 * tl + 2 * ts) * cost_bps / 1e4  # sell old + buy new, each leg
        rows.append({"date": t1, "long": rl, "short": rs, "univ": ru, "ls_gross": rl - rs, "ls_net": rl - rs - cost,
                     "turn_l": tl, "turn_s": ts, "n": len(s)})
        prevL, prevS = lo, hi
    return pd.DataFrame(rows).set_index("date")


def summarize(df, cost_bps):
    x = df["ls_net"]
    m, t = nw(x); m2, t2 = nw(x.loc["2013":]); m1, t1 = nw(x.loc[:"2012"])
    eq = (1 + x).cumprod()
    avg_turn = (df["turn_l"] + df["turn_s"]).mean() * 2
    be = df["ls_gross"].mean() / avg_turn * 1e4 if avg_turn > 0 else np.inf
    nj = x[x.index.month != 1]
    return {"n_months": int(len(x)), "mean_net_pct": m * 100, "nw_t": t, "sharpe": float(x.mean() / x.std() * np.sqrt(12)),
            "max_dd": float((eq / eq.cummax() - 1).min()), "first_half": [m1 * 100, t1], "2013_2022": [m2 * 100, t2],
            "breakeven_bps_per_side": float(be), "ex_january_mean_pct": float(nj.mean() * 100),
            "ex_january_t": nw(nj)[1], "long_minus_univ_pct": float((df["long"] - df["univ"]).mean() * 100),
            "univ_minus_short_pct": float((df["univ"] - df["short"]).mean() * 100),
            "avg_names": float(df["n"].mean()), "avg_monthly_turnover_per_leg": float(df[["turn_l", "turn_s"]].mean().mean())}


if __name__ == "__main__":
    ret, cl, dv = load_panel()
    res = {}
    for k, kw, c in [("V1", dict(top=1000, q=10), 10), ("V2", dict(top=500, q=10), 7), ("V3", dict(top=1000, q=5), 10),
                     ("V4_mom", dict(top=1000, q=10, signal="mom"), 10)]:
        df = backtest(ret, cl, dv, cost_bps=c, **kw)
        res[k] = summarize(df, c)
        if k == "V1":
            d20 = backtest(ret, cl, dv, cost_bps=20, **kw); res["V1_cost20"] = summarize(d20, 20)
        print(k, json.dumps(res[k]))
    (ROOT / "results" / "E008.json").write_text(json.dumps(res, indent=1))
