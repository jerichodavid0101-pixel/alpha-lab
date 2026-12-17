"""E049: 52-week-high proximity (H057). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import evaluate as ev  # noqa: E402

C = 30 / 1e4


def nw(x, lags=3):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


p = pd.read_parquet(ROOT / "data" / "panels" / "us_monthly.parquet")
p = p[p.date < ev.HOLDOUT_START]
px = p.pivot_table(index="date", columns="code", values="adjusted_close", aggfunc="last").sort_index()
cl = p.pivot_table(index="date", columns="code", values="close", aggfunc="last").reindex(px.index)
dv = cl * p.pivot_table(index="date", columns="code", values="volume", aggfunc="last").reindex(px.index)
print("panel", px.index[0].date(), px.index[-1].date())
ret = px.pct_change(fill_method=None).where(lambda x: x.abs() <= 2.0)
fwd = ret.shift(-1)
hi = px.rolling(12, min_periods=12).max()
sig = px / hi
mom = px.shift(1) / px.shift(12) - 1
base = (cl >= 5) & fwd.notna() & dv.notna() & sig.notna() & mom.notna()
dec = dv.where(base).rank(axis=1, pct=True).mul(10).clip(upper=9.999).floordiv(1)
fs, ds = fwd.where(base).stack(), dec.stack()
bm = fs.groupby([fs.index.get_level_values(0), ds.reindex(fs.index)]).transform("mean")
excess = (fs - bm).unstack().reindex(index=px.index, columns=px.columns)
elig = base & (dec >= 2)
s = sig.where(elig)
# many stocks sit exactly at their 12-month-end high (signal = 1, tied); rank ties with method="max" so all
# of them join the top group (deviation noted in results; average ranks left the top decile empty)
q = s.rank(axis=1, pct=True, method="max")


def w_of(mask):
    m = mask.astype(float)
    return m.div(m.sum(axis=1).replace(0, np.nan), axis=0).fillna(0.0)


def leg(w):
    r = (w * excess.fillna(0)).sum(axis=1)
    turn = (w - w.shift(1).fillna(0)).abs().sum(axis=1)
    return r, turn


wL, wS = w_of(q > 0.9), w_of(q <= 0.1)


def summarize(gross, turn, name):
    net = gross - C * turn
    ok = gross.index[(wL.sum(axis=1) > 0) & (gross.index < px.index[-1])]
    net, gross, turn = net.loc[ok], gross.loc[ok], turn.loc[ok]
    m, t = nw(net)
    out = {"months": int(len(net)), "first": str(ok[0].date()), "net_mean_pct": m * 100, "nw_t": t,
           "gross_mean_pct": float(gross.mean() * 100), "avg_turnover": float(turn.mean()),
           "net_sharpe": float(net.mean() / net.std() * np.sqrt(12)),
           "2001_2012": [nw(net.loc[:"2012"])[0] * 100, nw(net.loc[:"2012"])[1]],
           "2013_2022": [nw(net.loc["2013":])[0] * 100, nw(net.loc["2013":])[1]],
           "breakeven_bps_per_side": float(gross.mean() / turn.mean() * 1e4),
           "worst_month_pct": float(net.min() * 100), "worst_month": str(net.idxmin().date())}
    out["avg_names_long"] = float((wL > 0).sum(axis=1).loc[ok].mean())
    print(name, out)
    return out


res = {}
rL, tL = leg(wL); rS, tS = leg(wS)
res["V1"] = summarize(rL - rS, tL + tS, "V1")
res["V1"]["avg_names_per_leg"] = float((wL > 0).sum(axis=1)[wL.sum(axis=1) > 0].mean())
res["V2"] = summarize(rL, tL, "V2")
mt = mom.where(elig).rank(axis=1, pct=True)
g3, t3 = 0, 0
for lo, hi_ in [(0, 1 / 3), (1 / 3, 2 / 3), (2 / 3, 1.01)]:
    inb = (mt > lo) & (mt <= hi_)
    qq = s.where(inb).rank(axis=1, pct=True, method="max")
    a, ta = leg(w_of(qq > 0.9)); b, tb = leg(w_of(qq <= 0.1))
    g3 = g3 + (a - b) / 3; t3 = t3 + (ta + tb) / 3
res["V3_mom_neutral"] = summarize(g3, t3, "V3")
wL6 = sum(wL.shift(i).fillna(0) for i in range(6)) / 6
wS6 = sum(wS.shift(i).fillna(0) for i in range(6)) / 6
a, ta = leg(wL6); b, tb = leg(wS6)
res["V4_hold6"] = summarize(a - b, ta + tb, "V4")
(ROOT / "results" / "E049.json").write_text(json.dumps(res, indent=1))
