"""EF-013 core: data loading, baseline V1.0 signal, trade metrics, statistics.
All functions are pure; experiments import from here. Version: ef.py v1 (2026-12-16)."""
from __future__ import annotations
import numpy as np, pandas as pd
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; RAW = ROOT / "data" / "raw"

# Partitions fixed 2026-12-16 BEFORE any strategy outcome was computed (see HYPOTHESES.md §0)
PART = {"DEV": ("2000-05-26", "2012-12-31"), "VAL": ("2013-01-01", "2018-12-31"),
        "HOLD": ("2019-01-01", "2024-12-31"), "EXPOSED": ("2025-01-01", "2026-12-14"), "FWD": ("2026-12-15", "2099-01-01")}

def part_of(d):
    for k, (a, b) in PART.items():
        if pd.Timestamp(a) <= d <= pd.Timestamp(b): return k
    return None

def y(t):  # yahoo daily: open high low close (split-adj, not div-adj), adjclose, volume
    return pd.read_parquet(RAW / f"yahoo_{t.replace('^','IDX_').replace('=','_')}.parquet")

def pair(a="IWM", b="SPY", src="yahoo"):
    if src == "yahoo": A, B = y(a), y(b)
    else:
        A = pd.read_parquet(RAW / f"massive_day_{a}_{src}.parquet"); B = pd.read_parquet(RAW / f"massive_day_{b}_{src}.parquet")
        for X in (A, B):
            X["adjclose"] = X["close"]
    df = A.join(B, how="inner", lsuffix="_a", rsuffix="_b")
    return df

def signal_frame(df, closecol="close"):
    """Signal on day t from closes; trade on t+1 open->close. Returns frame indexed by SIGNAL date."""
    ra = df[f"{closecol}_a"].pct_change(); rb = df[f"{closecol}_b"].pct_change()
    out = pd.DataFrame({"ret_a": ra, "ret_b": rb, "rel": ra - rb})
    nxt = df.shift(-1)
    out["trade_date"] = pd.Series(df.index, index=df.index).shift(-1)
    out["oc"] = nxt["close_a"] / nxt["open_a"] - 1           # next-day open->close (IWM)
    out["oc_b"] = nxt["close_b"] / nxt["open_b"] - 1
    out["gap"] = nxt["open_a"] / df["close_a"] - 1             # overnight (raw close -> next open)
    out["cc1"] = df["adjclose_a"].shift(-1) / df["adjclose_a"] - 1   # t close -> t+1 close (total return)
    return out

def trades(sig, thr=-0.01, cost=0.001, col="rel", ret="oc"):
    t = sig[sig[col] <= thr].dropna(subset=[ret]).copy()
    t["gross"] = t[ret]; t["net"] = t[ret] - cost
    return t

def metrics(r: pd.Series, years: float | None = None, cost_note=None) -> dict:
    r = pd.Series(r).dropna(); n = len(r)
    if n == 0: return {"n": 0}
    w, l = r[r > 0], r[r < 0]
    eq = (1 + r).cumprod(); dd = float((eq / eq.cummax().clip(lower=1) - 1).min())
    cons = mx = 0
    for v in r:
        cons = cons + 1 if v < 0 else 0; mx = max(mx, cons)
    sd = r.std(ddof=1) if n > 1 else np.nan; dsd = np.sqrt((np.minimum(r, 0) ** 2).mean())
    q05 = r.quantile(0.05)
    m = dict(n=n, win=float((r > 0).mean()), mean=float(r.mean()), median=float(r.median()),
             avg_win=float(w.mean()) if len(w) else np.nan, avg_loss=float(l.mean()) if len(l) else np.nan,
             payoff=float(w.mean() / -l.mean()) if len(w) and len(l) else np.nan,
             pf=float(w.sum() / -l.sum()) if len(l) and l.sum() < 0 else np.inf,
             maxdd=dd, max_consec_loss=mx, t=float(r.mean() / (sd / np.sqrt(n))) if n > 2 and sd > 0 else np.nan,
             sharpe_trade=float(r.mean() / sd) if sd > 0 else np.nan, sortino_trade=float(r.mean() / dsd) if dsd > 0 else np.nan,
             worst=float(r.min()), best=float(r.max()), es5=float(r[r <= q05].mean()), total_compound=float(eq.iloc[-1] - 1))
    if years:
        m["trades_per_year"] = n / years
        m["ann_return"] = float(eq.iloc[-1] ** (1 / years) - 1)
        m["sharpe_ann_daily"] = float(r.sum() / years / (sd * np.sqrt(252))) if sd > 0 else np.nan  # strategy daily series, flat days = 0
    return m

def boot_ci(r, stat=np.mean, n=5000, block=1, seed=13):
    r = np.asarray(pd.Series(r).dropna()); rng = np.random.default_rng(seed); N = len(r)
    if N < 5: return (np.nan, np.nan)
    out = []
    for _ in range(n):
        if block <= 1: s = r[rng.integers(0, N, N)]
        else:
            st = rng.integers(0, N - block + 1, int(np.ceil(N / block))); s = np.concatenate([r[i:i + block] for i in st])[:N]
        out.append(stat(s))
    return tuple(np.percentile(out, [2.5, 97.5]))

def daily_block_boot_mean(daily, block=20, n=3000, seed=13):
    """Block bootstrap on the full daily strategy series (zeros on flat days) -> CI of mean per day."""
    return boot_ci(daily, n=n, block=block, seed=seed)

def years_between(a, b): return (pd.Timestamp(b) - pd.Timestamp(a)).days / 365.25

def fmt(m, keys=("n", "win", "mean", "median", "payoff", "pf", "maxdd", "t")):
    s = []
    for k in keys:
        v = m.get(k)
        if v is None: continue
        if k in ("win",): s.append(f"{k} {v:.1%}")
        elif k in ("mean", "median", "maxdd", "worst", "best", "avg_win", "avg_loss"): s.append(f"{k} {v*100:+.3f}%")
        elif isinstance(v, float): s.append(f"{k} {v:.2f}")
        else: s.append(f"{k} {v}")
    return " | ".join(s)
