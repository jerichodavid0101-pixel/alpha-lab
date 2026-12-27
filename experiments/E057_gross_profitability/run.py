"""E057: gross profitability (H062). Rules in prereg.md."""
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
        try:
            j = data.sec_json(f"https://data.sec.gov/api/xbrl/frames/us-gaap/{tag}/USD/CY{y}.json")
        except Exception:
            print(tag, y, "missing", flush=True); continue
        d = pd.DataFrame(j["data"])[["cik", "end", "val"]]
        fr.append(d); print(tag, y, len(d), flush=True)
    d = pd.concat(fr); d.to_parquet(f)
    return d




def first_of(tags, name):
    out = None
    for t in tags:
        d = annual(t).rename(columns={"val": name})
        d["cik"] = d.cik.astype(int)
        d = d.drop_duplicates(["cik", "end"])
        out = d if out is None else pd.concat([out, d[~d.set_index(["cik", "end"]).index.isin(out.set_index(["cik", "end"]).index)]])
    return out


GP = annual("GrossProfit").rename(columns={"val": "gp"}); GP["cik"] = GP.cik.astype(int)
GP = GP.drop_duplicates(["cik", "end"])
REV = first_of(["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet"], "rev")
COST = first_of(["CostOfRevenue", "CostOfGoodsAndServicesSold"], "cost")
RC = REV.merge(COST, on=["cik", "end"])
RC["gp"] = RC.rev - RC.cost
alt = RC[~RC.set_index(["cik", "end"]).index.isin(GP.set_index(["cik", "end"]).index)][["cik", "end", "gp"]]
X = pd.concat([GP[["cik", "end", "gp"]], alt])
print("gross profit firm-years: reported", len(GP), "constructed", len(alt))
A = pd.read_parquet(CACHE / "sec_frames_assets.parquet")
A["cik"] = A.cik.astype(int)
A = A.groupby(["cik", "q"]).val.max().rename("assets").reset_index()
X["end"] = pd.to_datetime(X.end)
X["q"] = X.end.dt.to_period("Q").astype(str)
X = X.merge(A, on=["cik", "q"])
X = X[X.assets > 0]
X["acc"] = -(X.gp / X.assets)      # negative so the E056 machinery's "long lowest signal" = long highest gpa
X = X[X.acc.abs() <= 3].drop_duplicates(["cik", "end"])
print("firm-years", len(X), X.end.min().date(), X.end.max().date())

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

X = X[X.cik.isin(M.index)]
X["sym"] = M.loc[X.cik].values
X = X[X.sym.isin(px.columns)]
X["avail"] = X.end + pd.DateOffset(months=4)
X["expire"] = X.avail + pd.DateOffset(months=14)
print("matched firm-years", len(X), "firms", X.sym.nunique())
G = pd.DataFrame(np.nan, index=px.index, columns=px.columns)
for t in px.index:
    cur = X[(X.avail <= t) & (X.expire > t)].sort_values("end").groupby("sym").acc.last()
    if len(cur):
        G.loc[t, cur.index] = cur.values
G = G.loc[:, ~G.columns.duplicated()]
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
(ROOT / "results" / "E057.json").write_text(json.dumps(res, indent=1))
