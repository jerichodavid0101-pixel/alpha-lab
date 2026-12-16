"""E046: insider SELLING clusters (short side), monthly portfolio vs dollar-volume-decile benchmark. Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import evaluate as ev  # noqa: E402


def nw(x, lags=3):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


p = pd.read_parquet(ROOT / "data" / "panels" / "us_monthly.parquet")
p = p[p.date < ev.HOLDOUT_START]
px = p.pivot_table(index="date", columns="code", values="adjusted_close", aggfunc="last").sort_index()
cl = p.pivot_table(index="date", columns="code", values="close", aggfunc="last").reindex(px.index)
dv = cl * p.pivot_table(index="date", columns="code", values="volume", aggfunc="last").reindex(px.index)
ret = px.pct_change(fill_method=None).where(lambda x: x.abs() <= 2.0)
fwd = ret.shift(-1)
elig = (cl >= 5) & fwd.notna() & dv.notna()
dec = dv.where(elig).rank(axis=1, pct=True).mul(10).clip(upper=9.999).floordiv(1)  # 0..9
bench = pd.DataFrame(index=fwd.index, columns=fwd.columns, dtype=float)
for t in fwd.index:
    f, d = fwd.loc[t].where(elig.loc[t]), dec.loc[t]
    m = f.groupby(d).mean()
    bench.loc[t] = d.map(m)
excess = fwd - bench

ins = pd.read_parquet(ROOT / "data" / "panels" / "insider_sales_2006_2022.parquet")
ins = ins[ins["value"].notna() & (ins["value"] > 0)]
ins["sym"] = ins["ISSUERTRADINGSYMBOL"].str.upper().str.strip().str.replace(".", "-", regex=False)
ins["m"] = ins["FILING_DATE"].dt.to_period("M")
g = ins.groupby(["sym", "m"]).agg(n_ins=("RPTOWNERCIK", "nunique"), val=("value", "sum")).reset_index()
me = pd.Series(px.index, index=px.index.to_period("M"))


def events(min_ins, min_val, exact_single=False):
    e = g[(g.val >= min_val) & ((g.n_ins == 1) if exact_single else (g.n_ins >= min_ins))]
    e = e[e.m.isin(me.index)]
    e = e.assign(date=e.m.map(me))
    e = e[e.sym.isin(px.columns)]
    return e


def portfolio(e, H, cost_bps=30.0):
    sig = pd.DataFrame(False, index=px.index, columns=px.columns)
    for _, r in e.iterrows():
        sig.loc[r.date, r.sym] = True
    hold = sig.astype(int).rolling(H, min_periods=1).max().astype(bool) & elig
    rows = []; prev = set()
    for t in px.index:
        names = set(hold.columns[hold.loc[t].values])
        if not names:
            prev = set(); continue
        x = excess.loc[t, list(names)].dropna()
        if x.empty:
            continue
        turn = len(names ^ prev) / max(len(names), 1)
        dd = dec.loc[t, list(x.index)]
        rows.append({"date": t, "gross": x.mean(), "net": x.mean() - turn * cost_bps / 1e4, "n": len(x),
                     "top8": x[dd >= 2].mean() if (dd >= 2).any() else np.nan, "turn": turn})
        prev = names
    return pd.DataFrame(rows).set_index("date")


res = {}
for k, (mi, mv, H) in {"V1": (3, 1e6, 3), "V2": (3, 1e6, 1), "V3": (3, 1e6, 6), "V4": (2, 2.5e5, 3)}.items():
    e = events(mi, mv)
    df = portfolio(e, H)
    df = df.loc["2006-02":]
    s = -df.gross - df.turn * 30 / 1e4          # short strategy, net of costs
    m, t = nw(s); m2, t2 = nw(s.loc["2013":]); m1, t1 = nw(s.loc[:"2012"]); m8, t8 = nw(df.top8)
    g_short = -df.gross.mean()
    be = g_short / df.turn.mean() * 1e4 if df.turn.mean() > 0 else np.inf
    res[k] = {"n_events": int(len(e)), "months": int(len(df)), "avg_names": float(df.n.mean()),
              "short_net_mean_pct": m * 100, "nw_t": t, "ann_short_net_pct": m * 1200,
              "gross_event_excess_pct": float(df.gross.mean() * 100),
              "info_ratio": float(s.mean() / s.std() * np.sqrt(12)),
              "2006_2012": [m1 * 100, t1], "2013_2022": [m2 * 100, t2], "top8_event_excess": [m8 * 100, t8],
              "breakeven_bps_per_side": float(be), "avg_turnover": float(df.turn.mean())}
    print(k, json.dumps(res[k]))
(ROOT / "results" / "E046.json").write_text(json.dumps(res, indent=1))
