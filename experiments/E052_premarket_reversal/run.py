"""E052: pre-market earnings reversal on ranks 1001-2000 (H059). Rules in prereg.md."""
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


p = pd.read_parquet(ROOT / "data" / "panels" / "us_monthly.parquet")
p = p[(p.date < ev.HOLDOUT_START) & (p.close >= 5)].copy()
p["dv"] = p.close * p.volume
p["rank"] = p.groupby("date")["dv"].rank(ascending=False)
rk = p.pivot_table(index="date", columns="code", values="rank", aggfunc="last")
me = pd.Series(rk.index, index=rk.index.to_period("M"))

E = pd.read_parquet(ROOT / "data" / "panels" / "earnings_8k202.parquet")
E["acc"] = pd.to_datetime(E.acceptanceDateTime, utc=True, errors="coerce").dt.tz_convert("America/New_York")
E = E.dropna(subset=["acc"])
E = E[(E.acc >= pd.Timestamp("2006-01-01", tz="America/New_York")) & (E.acc <= pd.Timestamp("2022-09-30", tz="America/New_York"))]
E = E[E.form == "8-K"].drop_duplicates(["sym", "filingDate"])
spy = data.yahoo("SPY", "2005-01-01")["adjclose"]
cal = spy.index
def day0(ts):
    d = pd.Timestamp(ts.date())
    i = cal.searchsorted(d)
    if i < len(cal) and cal[i] == d and ts.hour * 60 + ts.minute >= 16 * 60:
        i += 1
    return i
E["i0"] = [day0(t) for t in E.acc]
E = E[E.i0 + 62 < len(cal)]
E["d0"] = cal[E.i0.values]
pm = (E.d0.dt.to_period("M") - 1).map(me)
E["rank"] = [rk.at[d, s] if (pd.notna(d) and s in rk.columns) else np.nan for d, s in zip(pm, E.sym)]
E = E[(E["rank"] > 1000) & (E["rank"] <= 2000)]
print("events", len(E), "tickers", E.sym.nunique(), flush=True)


def fetch(sym):
    try:
        return sym, data.eodhd_eod(f"{sym}.US", "2005-06-01")["adjclose"]
    except Exception:
        return sym, None


with ThreadPoolExecutor(8) as exe:
    prices = dict(exe.map(fetch, sorted(E.sym.unique())))
rows = []
for r in E.itertuples():
    px = prices.get(r.sym)
    if px is None:
        continue
    idx = [cal[r.i0 - 1], cal[r.i0 + 1], cal[r.i0 + 2], cal[r.i0 + 22], cal[r.i0 + 62]]
    a = px.reindex(idx).values; b = spy.reindex(idx).values
    if np.isnan(a).any() or (a <= 0).any():
        continue
    ear = a[1] / a[0] - b[1] / b[0]
    h60 = a[4] / a[2] - b[4] / b[2]; h20 = a[3] / a[2] - b[3] / b[2]
    if abs(ear) > 1 or abs(h60) > 3:
        continue
    rows.append({"sym": r.sym, "d0": r.d0, "ear": ear, "h60": h60, "h20": h20, "rank": r.rank,
                 "after": r.acc.hour >= 16, "hhmm": r.acc.hour * 100 + r.acc.minute})
D = pd.DataFrame(rows)
D["q"] = D.d0.dt.to_period("Q")
cost = 0.004
res = {"events_priced": int(len(D))}


def run(D, ncut, hcol):
    out = []
    qs = sorted(D.q.unique())
    for i in range(1, len(qs)):
        prev = D[D.q == qs[i - 1]].ear; cur = D[D.q == qs[i]].copy()
        lo, hi = prev.quantile(1 / ncut), prev.quantile(1 - 1 / ncut)
        cur["side"] = np.where(cur.ear >= hi, 1, np.where(cur.ear <= lo, -1, 0))
        out.append(cur[cur.side != 0])
    X = pd.concat(out)
    X["m"] = X.d0.dt.to_period("M")
    # reversal: long the low-EAR decile, short the high-EAR decile, each leg pays cost
    L = X[X.side == -1].groupby("m")[hcol].mean() - cost
    S = X[X.side == 1].groupby("m")[hcol].mean() + cost
    ls = (L - S).dropna()
    return X, ls, L



A, B = D[D.after], D[~D.after]
res["group_sizes"] = {"after_close": int(len(A)), "before_close": int(len(B)), "first_event": str(D.d0.min().date())}
out = {}
for k, (G, nc, hcol) in {"V1": (B, 10, "h60"), "V2": (B, 10, "h20"), "V3": (B, 5, "h60"), "V4": (A, 10, "h60")}.items():
    X, ls, L = run(G, nc, hcol)
    out[k] = ls
    m, t = nw(ls); m2, t2 = nw(ls.loc["2013":]); m1, t1 = nw(ls.loc[:"2012"]); ml, tl = nw(L)
    res[k] = {"events_in_portfolio": int(len(X)), "months": int(len(ls)), "rev_net_mean_pct": m * 100, "nw_t": t,
              "2006_2012": [m1 * 100, t1], "2013_2022": [m2 * 100, t2], "long_low_ear_leg_net_vs_spy_pct": [ml * 100, tl]}
    print(k, json.dumps(res[k]), flush=True)
dd = (out["V1"] - out["V4"]).dropna(); m, t = nw(dd)
res["V1_minus_V4"] = {"months": int(len(dd)), "diff_pct": m * 100, "nw_t": t}
print("diff", res["V1_minus_V4"], res["group_sizes"])
(ROOT / "results" / "E052.json").write_text(json.dumps(res, indent=1))
