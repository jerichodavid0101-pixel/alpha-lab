"""E054: net share issuance (H058). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402

C = 30 / 1e4
CACHE = ROOT / "data" / "cache" / "sec_frames_shares.parquet"


def nw(x, lags=3):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


if CACHE.exists():
    S = pd.read_parquet(CACHE)
else:
    fr = []
    for q in pd.period_range("2010Q1", "2022Q3", freq="Q"):
        j = data.sec_json(f"https://data.sec.gov/api/xbrl/frames/dei/EntityCommonStockSharesOutstanding/shares/CY{q.year}Q{q.quarter}I.json")
        d = pd.DataFrame(j["data"])[["cik", "val"]]
        d["q"] = str(q)
        fr.append(d)
        print(q, len(d), flush=True)
    S = pd.concat(fr)
    S.to_parquet(CACHE)
S["cik"] = S.cik.astype(int)
S = S.groupby(["cik", "q"]).val.max().unstack()          # cik x quarter
S = S.where(S > 0)
# CIK -> ticker from our SEC panels (latest symbol seen)
m1 = pd.concat([pd.read_parquet(ROOT / "data" / "panels" / f, columns=["ISSUERCIK", "ISSUERTRADINGSYMBOL", "FILING_DATE"])
                for f in ["insider_purchases_2006_2022.parquet", "insider_sales_2006_2022.parquet"]])
m1 = m1.rename(columns={"ISSUERCIK": "cik", "ISSUERTRADINGSYMBOL": "sym", "FILING_DATE": "d"})
m2 = pd.read_parquet(ROOT / "data" / "panels" / "earnings_8k202.parquet", columns=["cik", "sym", "filingDate"]).rename(columns={"filingDate": "d"})
m2["d"] = pd.to_datetime(m2.d)
M = pd.concat([m1, m2]).dropna()
M["cik"] = pd.to_numeric(M.cik, errors="coerce")
M = M.dropna(subset=["cik"])
M["cik"] = M.cik.astype(int)
M["sym"] = M.sym.astype(str).str.upper().str.strip().str.replace(".", "-", regex=False)
M = M[M.d < "2023-01-01"].sort_values("d").groupby("cik").sym.last()

p = pd.read_parquet(ROOT / "data" / "panels" / "us_monthly.parquet")
p = p[p.date < ev.HOLDOUT_START]
px = p.pivot_table(index="date", columns="code", values="adjusted_close", aggfunc="last").sort_index()
cl = p.pivot_table(index="date", columns="code", values="close", aggfunc="last").reindex(px.index)
dv = cl * p.pivot_table(index="date", columns="code", values="volume", aggfunc="last").reindex(px.index)
ret = px.pct_change(fill_method=None).where(lambda x: x.abs() <= 2.0)
fwd = ret.shift(-1)
fac = px / cl
jump = (fac / fac.shift(1))
split = jump.where(np.log(jump).abs() > 0.14, 1.0).fillna(1.0)   # >15% factor jumps = splits
cum_split = split.cumprod()

S = S[S.index.isin(M.index)]
S.index = M.loc[S.index].values
S = S.groupby(level=0).max()
S = S[S.index.isin(px.columns)]
qs = list(S.columns)
print("firms with shares + price", len(S), "quarters", qs[0], qs[-1])
G = pd.DataFrame(np.nan, index=px.index, columns=px.columns)
for t in px.index:
    usable = [q for q in qs if (pd.Period(q, "Q").end_time.normalize() + pd.DateOffset(months=3)) <= t]
    if len(usable) < 5:
        continue
    qn, qo = usable[-1], usable[-5]
    e_new = pd.Period(qn, "Q").end_time.normalize(); e_old = pd.Period(qo, "Q").end_time.normalize()
    i_new = px.index.searchsorted(e_new, side="right") - 1; i_old = px.index.searchsorted(e_old, side="right") - 1
    sp = cum_split.iloc[i_new] / cum_split.iloc[i_old]          # split factor between the two cover dates
    g = np.log(S[qn] / S[qo]).reindex(px.columns) - np.log(sp.reindex(px.columns))
    G.loc[t] = g.where(g.abs() <= np.log(3))
base = (cl >= 5) & fwd.notna() & dv.notna()
dec = dv.where(base).rank(axis=1, pct=True).mul(10).clip(upper=9.999).floordiv(1)
fs, ds = fwd.where(base).stack(), dec.stack()
bm = fs.groupby([fs.index.get_level_values(0), ds.reindex(fs.index)]).transform("mean")
excess = (fs - bm).unstack().reindex(index=px.index, columns=px.columns)
drank = dv.where(base).rank(axis=1, ascending=False)


def w_of(mask):
    m = mask.astype(float)
    return m.div(m.sum(axis=1).replace(0, np.nan), axis=0).fillna(0.0)


def leg(w):
    return (w * excess.fillna(0)).sum(axis=1), (w - w.shift(1).fillna(0)).abs().sum(axis=1)


def summarize(gross, turn, active, name, nL):
    ok = active[active & (active.index < px.index[-1])].index
    net = (gross - C * turn).loc[ok]; gross = gross.loc[ok]; turn = turn.loc[ok]
    m, t = nw(net)
    out = {"months": int(len(net)), "first": str(ok[0].date()), "net_mean_pct": m * 100, "nw_t": t,
           "gross_mean_pct": float(gross.mean() * 100), "avg_turnover": float(turn.mean()),
           "net_sharpe": float(net.mean() / net.std() * np.sqrt(12)),
           "2011_2016": [nw(net.loc[:"2016"])[0] * 100, nw(net.loc[:"2016"])[1]],
           "2017_2022": [nw(net.loc["2017":])[0] * 100, nw(net.loc["2017":])[1]],
           "breakeven_bps_per_side": float(gross.mean() / turn.mean() * 1e4), "avg_names_leg": float(nL.loc[ok].mean()),
           "worst_month_pct": float(net.min() * 100)}
    print(name, out, flush=True)
    return out


res = {}
for k, univ in {"V1": (dec >= 2), "V4": (drank <= 500)}.items():
    s = G.where(base & univ)
    q = s.rank(axis=1, pct=True)
    wL, wS = w_of(q <= 0.1), w_of(q > 0.9)
    rL, tL = leg(wL); rS, tS = leg(wS)
    act = (wL.sum(axis=1) > 0) & (wS.sum(axis=1) > 0)
    nL = (wL > 0).sum(axis=1)
    res[k] = summarize(rL - rS, tL + tS, act, k, nL)
    if k == "V1":
        res["V2_long_only"] = summarize(rL, tL, act, "V2", nL)
        res["V3_short_only"] = summarize(-rS, tS, act, "V3", (wS > 0).sum(axis=1))
        res["signal_coverage_avg"] = float(s.notna().sum(axis=1)[act].mean())
(ROOT / "results" / "E054.json").write_text(json.dumps(res, indent=1))
