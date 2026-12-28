"""E058: cash-flow yield value (H063). Rules in prereg.md."""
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
CACHE = ROOT / "data" / "cache"


def nw(x, lags=3):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


def annual(tag):
    f = CACHE / f"sec_frames_{tag}_annual.parquet"
    if f.exists():
        return pd.read_parquet(f)
    fr = []
    for y in range(2009, 2022):
        j = data.sec_json(f"https://data.sec.gov/api/xbrl/frames/us-gaap/{tag}/USD/CY{y}.json")
        d = pd.DataFrame(j["data"])[["cik", "end", "val"]]
        fr.append(d); print(tag, y, len(d), flush=True)
    d = pd.concat(fr); d.to_parquet(f)
    return d


X = annual("NetCashProvidedByUsedInOperatingActivities").rename(columns={"val": "cfo"})
X["cik"] = X.cik.astype(int)
X["end"] = pd.to_datetime(X.end)
X = X.drop_duplicates(["cik", "end"])
SH = pd.read_parquet(CACHE / "sec_frames_shares.parquet")
SH["cik"] = SH.cik.astype(int)
SH = SH.groupby(["cik", "q"]).val.max().unstack()
SH = SH.where(SH > 0)
print("cfo firm-years", len(X))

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
jump = fac / fac.shift(1)
split = jump.where(np.log(jump).abs() > 0.14, 1.0).fillna(1.0)
cum_split = split.cumprod()
X = X[X.cik.isin(M.index)]
X["sym"] = M.loc[X.cik].values
X = X[X.sym.isin(px.columns)]
X["avail"] = X.end + pd.DateOffset(months=4)
X["expire"] = X.avail + pd.DateOffset(months=14)
SH = SH[SH.index.isin(M.index)]
SH.index = M.loc[SH.index].values
SH = SH.groupby(level=0).max()
SH = SH[SH.index.isin(px.columns)]
qs = list(SH.columns)
print("matched cfo firm-years", len(X), "firms", X.sym.nunique(), "share firms", len(SH))
CFO = pd.DataFrame(np.nan, index=px.index, columns=px.columns)
SHR = pd.DataFrame(np.nan, index=px.index, columns=px.columns)
for t in px.index:
    cur = X[(X.avail <= t) & (X.expire > t)].sort_values("end").groupby("sym").cfo.last()
    if len(cur):
        CFO.loc[t, cur.index] = cur.values
    usable = [q for q in qs if (pd.Period(q, "Q").end_time.normalize() + pd.DateOffset(months=3)) <= t]
    if usable:
        qn = usable[-1]
        i_q = px.index.searchsorted(pd.Period(qn, "Q").end_time.normalize(), side="right") - 1
        adj = (cum_split.loc[t] / cum_split.iloc[i_q]).reindex(SH.index)
        SHR.loc[t, SH.index] = (SH[qn] * adj).values
mcap = cl * SHR
cfy = CFO / mcap
cfy = cfy.where(cfy.abs() <= 2)
G = -cfy                      # machinery longs the lowest signal -> long highest cash-flow yield
G_pos = G.where(CFO > 0)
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
for k, (Gk, univ) in {"V1": (G, dec >= 2), "V3_pos_cfo": (G_pos, dec >= 2), "V4": (G, drank <= 500)}.items():
    s = Gk.where(base & univ)
    q = s.rank(axis=1, pct=True)
    wL, wS = w_of(q <= 0.1), w_of(q > 0.9)
    rL, tL = leg(wL); rS, tS = leg(wS)
    act = (wL.sum(axis=1) > 0) & (wS.sum(axis=1) > 0)
    nL = (wL > 0).sum(axis=1)
    res[k] = summarize(rL - rS, tL + tS, act, k, nL)
    if k == "V1":
        res["V2_long_only"] = summarize(rL, tL, act, "V2", nL)
        res["signal_coverage_avg"] = float(s.notna().sum(axis=1)[act].mean())
(ROOT / "results" / "E058.json").write_text(json.dumps(res, indent=1))
