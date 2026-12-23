"""E053: Binance new-listing fade (H055). Rules in prereg.md."""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data  # noqa: E402

FM = json.loads((ROOT / "data" / "cache" / "binance_spot_first_months.json").read_text())
QUOTES = ("USDT", "BUSD", "BTC", "BNB")


def base_of(s):
    for q in QUOTES:
        if s.endswith(q) and len(s) > len(q):
            return s[: -len(q)]
    return None


first = {}
for s, (a, b) in FM.items():
    bs = base_of(s)
    if a and bs:
        first[bs] = min(first.get(bs, "9999"), a)
cands = []
for s, (a, b) in FM.items():
    if s.endswith("USDT") and a and base_of(s) and a == first[base_of(s)] and "2019-01" <= a <= "2022-06":
        bs = base_of(s)
        if bs.endswith(("UP", "DOWN", "BULL", "BEAR")) or bs in ("BUSD", "USDC", "TUSD", "PAX", "USDP", "DAI", "UST", "FDUSD"):
            continue                      # leveraged tokens and stablecoins are not listings of new assets
        cands.append((s, a))
print("candidate listings", len(cands), flush=True)
btc = data.binance_monthly("spot_1d", "BTCUSDT", "2018-12")
btc = btc[btc.index < "2023-01-01"].close


def get(c):
    s, a = c
    end = str(pd.Period(a, "M") + 5)
    try:
        return s, data.binance_monthly("spot_1d", s, a, end)
    except Exception:
        return s, None


with ThreadPoolExecutor(8) as ex:
    K = dict(ex.map(get, cands))
COST, BORROW = 0.002, 0.001
rows = []
for s, a in cands:
    k = K.get(s)
    if k is None or len(k) < 33:
        continue
    c = k.close
    d0 = c.index[0]
    if d0 < pd.Timestamp("2019-01-01") or d0 > pd.Timestamp("2022-06-30"):
        continue
    b = btc.reindex(c.index)

    def rel(h):
        if len(c) <= 1 + h or pd.isna(b.iloc[1 + h]) or pd.isna(b.iloc[1]):
            return np.nan
        return (c.iloc[1 + h] / c.iloc[1] - 1) - (b.iloc[1 + h] / b.iloc[1] - 1)
    r7, r30, r90 = rel(7), rel(30), rel(90)
    rows.append({"sym": s, "d0": d0, "day0_1_ret": c.iloc[1] / k.open.iloc[0] - 1,
                 "V1": -r30 - COST - BORROW * 30, "V2": -r7 - COST - BORROW * 7,
                 "V3": -r90 - COST - BORROW * 90 if pd.notna(r90) else np.nan, "V4": r7 - COST, "rel30": r30})
D = pd.DataFrame(rows)
D["m"] = D.d0.dt.to_period("M")
print("events", len(D), D.d0.min().date(), D.d0.max().date())


def ct(x, g):
    ok = x.notna(); x, g = x[ok], g[ok]
    f = sm.OLS(x.values, np.ones(len(x))).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(g)[0]})
    return float(f.params[0]), float(f.tvalues[0])


res = {"events": int(len(D)), "first": str(D.d0.min().date()), "last": str(D.d0.max().date()),
       "median_day0_to_day1_pct": float(D.day0_1_ret.median() * 100)}
for v in ["V1", "V2", "V3", "V4"]:
    m, t = ct(D[v], D.m)
    early = D[D.d0 < "2021-01-01"]; late = D[D.d0 >= "2021-01-01"]
    res[v] = {"n": int(D[v].notna().sum()), "net_mean_pct": m * 100, "t": t, "median_pct": float(D[v].median() * 100),
              "hit": float((D[v].dropna() > 0).mean()), "2019_2020_pct": float(early[v].mean() * 100),
              "n_2019_2020": int(early[v].notna().sum()), "2021_2022_pct": float(late[v].mean() * 100)}
    print(v, res[v])
res["gross_rel30_mean_pct"] = float(D.rel30.mean() * 100); res["gross_rel30_median_pct"] = float(D.rel30.median() * 100)
print(res["gross_rel30_mean_pct"], res["gross_rel30_median_pct"])
D.drop(columns="m").to_csv(ROOT / "results" / "E053_events.csv", index=False)
(ROOT / "results" / "E053.json").write_text(json.dumps(res, indent=1))
