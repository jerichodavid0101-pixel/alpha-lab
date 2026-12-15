"""E010: insider purchases in liquid stocks, daily event study. Rules in prereg.md."""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402


def nw(x, lags=3):
    x = pd.Series(x).dropna()
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="HAC", cov_kwds={"maxlags": lags})
    return float(f.params[0]), float(f.tvalues[0])


# liquidity deciles at month-ends
p = pd.read_parquet(ROOT / "data" / "panels" / "us_monthly.parquet")
p = p[p.date < ev.HOLDOUT_START]
cl = p.pivot_table(index="date", columns="code", values="close", aggfunc="last").sort_index()
dv = cl * p.pivot_table(index="date", columns="code", values="volume", aggfunc="last").reindex(cl.index)
dec = dv.where(cl >= 5).rank(axis=1, pct=True).mul(10).clip(upper=9.999).floordiv(1)

ins = pd.read_parquet(ROOT / "data" / "panels" / "insider_purchases_2006_2022.parquet")
ins = ins[ins["value"].notna() & (ins["value"] > 0) & ins.FILING_DATE.notna()]
ins["sym"] = ins["ISSUERTRADINGSYMBOL"].str.upper().str.strip().str.replace(".", "-", regex=False)
ins["officer"] = ins["RPTOWNER_RELATIONSHIP"].fillna("").str.contains("Officer") & True
ev_ = ins.groupby(["sym", "FILING_DATE"]).agg(val=("value", "sum")).reset_index()
ev_ = ev_[(ev_.val >= 1e5) & (ev_.FILING_DATE >= "2006-01-01") & (ev_.FILING_DATE <= "2022-09-30")]
# officer (CEO/CFO etc.) flag: relationship field in this dataset is coarse; use 'Officer' as proxy
off = ins[ins.officer].groupby(["sym", "FILING_DATE"]).size().rename("n_off").reset_index()
ev_ = ev_.merge(off, on=["sym", "FILING_DATE"], how="left").fillna({"n_off": 0})
# liquidity filter at previous month-end
pme = ev_.FILING_DATE.dt.to_period("M") - 1
me = pd.Series(cl.index, index=cl.index.to_period("M"))
ev_["pme"] = pme.map(me)
ev_ = ev_[ev_.sym.isin(dec.columns) & ev_.pme.notna()]
ev_["dec"] = [dec.at[d, s] if d in dec.index else np.nan for d, s in zip(ev_.pme, ev_.sym)]
ev_ = ev_[ev_.dec >= 2].sort_values(["sym", "FILING_DATE"])
keep, last = [], {}
for s, d in zip(ev_.sym, ev_.FILING_DATE):
    k = s not in last or (d - last[s]).days > 30
    keep.append(k)
    if k:
        last[s] = d
ev_ = ev_[keep]
print("events", len(ev_), "tickers", ev_.sym.nunique(), flush=True)


def fetch(sym):
    try:
        return sym, data.eodhd_eod(f"{sym}.US", "2005-06-01")["adjclose"]
    except Exception:
        return sym, None


with ThreadPoolExecutor(8) as exe:
    prices = dict(exe.map(fetch, sorted(ev_.sym.unique())))
spy = data.yahoo("SPY", "2005-01-01")["adjclose"]; iwm = data.yahoo("IWM", "2005-01-01")["adjclose"]
cal = spy.index
rows = []
for r in ev_.itertuples():
    px = prices.get(r.sym)
    if px is None or px.empty:
        continue
    i0 = cal.searchsorted(r.FILING_DATE, side="right")  # first trading day after filing
    if i0 >= len(cal):
        continue
    d0 = cal[i0]
    out = {"sym": r.sym, "date": d0, "n_off": r.n_off}
    for H in [21, 63]:
        if i0 + H >= len(cal):
            continue
        d1 = cal[i0 + H]
        if d1 >= ev.HOLDOUT_START:
            continue
        a = px.reindex([d0, d1]).values
        if np.isnan(a).any() or a[0] <= 0:
            continue
        rs = a[1] / a[0] - 1
        if abs(rs) > 3:
            continue
        out[f"r{H}"] = rs
        out[f"spy{H}"] = spy.loc[d1] / spy.loc[d0] - 1
        out[f"iwm{H}"] = iwm.loc[d1] / iwm.loc[d0] - 1
    rows.append(out)
E = pd.DataFrame(rows)
cost = 0.002
res = {"n_events": int(len(E)), "n_tickers_priced": int(sum(v is not None for v in prices.values())),
       "n_tickers": int(len(prices))}
def calendar(abn):
    m = abn.groupby(E.loc[abn.index, "date"].dt.to_period("M")).mean()
    return m
for k, (H, bm, mask) in {"V1": (21, "spy", None), "V2": (63, "spy", None), "V3": (21, "iwm", None),
                         "V4_officer": (21, "spy", E.n_off > 0)}.items():
    sub = E if mask is None else E[mask]
    abn = (sub[f"r{H}"] - sub[f"{bm}{H}"] - cost).dropna()
    m = calendar(abn)
    mu, t = nw(m); mu2, t2 = nw(m.loc["2013":]); mu1, t1 = nw(m.loc[:"2012"])
    res[k] = {"events": int(len(abn)), "events_per_month": float(abn.groupby(sub.loc[abn.index, "date"].dt.to_period("M")).size().mean()),
              "mean_net_abn_per_event_pct": float(abn.mean() * 100), "median_pct": float(abn.median() * 100),
              "calendar_mean_pct": mu * 100, "nw_t": t, "2006_2012": [mu1 * 100, t1], "2013_2022": [mu2 * 100, t2],
              "hit_rate": float((abn > 0).mean())}
    print(k, json.dumps(res[k]), flush=True)
(ROOT / "results" / "E010.json").write_text(json.dumps(res, indent=1))
