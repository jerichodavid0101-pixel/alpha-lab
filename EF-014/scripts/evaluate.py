"""EF-014 backtest engine and statistics (pre-registered in PROTOCOL.md)."""
import numpy as np, pandas as pd
from scipy import stats
PARTS = {"DEV": ("2018-01-02", "2021-12-31"), "VAL": ("2022-01-03", "2023-12-29"), "HOLD": ("2024-01-02", "2026-12-15")}
def part_of(d):
    for k, (a, b) in PARTS.items():
        if pd.Timestamp(a) <= d <= pd.Timestamp(b): return k
    return None
def cost_bp(adv, craw, dirn, hz):
    c = 10 + np.where(adv < 1e7, 10, 0) + np.where(craw < 5, 20, 0)
    return c + (2 * hz if dirn < 0 else 0)  # shorts: +2bp/day borrow
class Engine:
    def __init__(self, F):
        self.F = F; c = F["c"]; self.idx = c.index
        self.cff = c.ffill(limit=10)  # stock stops trading: exit at last available close (no delisting return)
        self.o1 = F["o"].shift(-1)
        self.bad = (~F["valid_day"] & c.notna()).astype(float)
        self.univ = F["valid_day"] & (F["craw"] >= 3) & (F["adv20"] >= 1e6) & (F["hist"] >= 260)
        self._bench = {}
    def fwd(self, hz):
        r = self.cff.shift(-hz) / self.o1 - 1
        badwin = self.bad[::-1].rolling(hz + 1, min_periods=1).max()[::-1].shift(-1) > 0
        return r.mask(badwin)
    def bench(self, hz):
        if hz not in self._bench:
            r = self.fwd(hz).where(self.univ).clip(-0.9, 3.0); self._bench[hz] = r.mean(axis=1)
        return self._bench[hz]
    def trades(self, h, mask):
        hz, dirn = h["horizon"], h["dir"]
        m = mask.fillna(False).to_numpy().copy()
        # de-duplicate: same ticker cannot re-fire within its own holding window
        last = np.full(m.shape[1], -10**9)
        rows, cols = np.nonzero(m)
        order = np.lexsort((rows, cols)); keep = np.zeros(len(rows), bool)
        prev_c, prev_r = -1, -10**9
        for k in order:
            r_, c_ = rows[k], cols[k]
            if c_ != prev_c: prev_r = -10**9; prev_c = c_
            if r_ - prev_r >= hz: keep[k] = True; prev_r = r_
        rows, cols = rows[keep], cols[keep]
        R = self.fwd(hz).to_numpy(); Bm = self.bench(hz).to_numpy()
        adv = self.F["adv20"].to_numpy(); cr = self.F["craw"].to_numpy()
        df = pd.DataFrame(dict(date=self.idx[rows], ticker=self.F["c"].columns[cols], ret=R[rows, cols], bench=Bm[rows],
                               adv20=adv[rows, cols], craw=cr[rows, cols]))
        df = df.dropna(subset=["ret", "bench"])
        df["gross_x"] = dirn * (df.ret - df.bench); df["gross_raw"] = dirn * df.ret
        df["cost"] = cost_bp(df.adv20, df.craw, dirn, hz) / 1e4
        df["net_x"] = df.gross_x - df.cost; df["net_raw"] = df.gross_raw - df.cost
        df["part"] = df.date.map(part_of)
        # purge: exit must fall inside the signal's partition
        pos = self.idx.get_indexer(df.date); ex = self.idx[np.minimum(pos + hz, len(self.idx) - 1)]
        df["exit_date"] = ex; df = df[[part_of(e) == p for e, p in zip(ex, df.part)]]
        return df
def nw_t(x, lags):
    x = np.asarray(x, float); n = len(x)
    if n < 5: return np.nan
    e = x - x.mean(); s = (e @ e) / n
    for L in range(1, min(lags, n - 1) + 1): s += 2 * (1 - L / (lags + 1)) * (e[L:] @ e[:-L]) / n
    return x.mean() / np.sqrt(s / n) if s > 0 else np.nan
def summarize(t, hz, eligible_days, eligible_stockdays):
    if len(t) == 0: return dict(n=0)
    d = t.groupby("date").net_x.mean()
    tt = nw_t(d.to_numpy(), hz); p = 1 - stats.t.cdf(tt, max(len(d) - 1, 1)) if np.isfinite(tt) else np.nan
    yrs = t.groupby(t.date.dt.year).net_x.mean()
    w = t.net_x
    return dict(n=len(t), signal_days=len(d), coverage=len(d) / eligible_days, rate_per_1000=1000 * len(t) / eligible_stockdays,
                per_day=len(t) / eligible_days, mean_net_x=w.mean(), median_net_x=w.median(), mean_gross_x=t.gross_x.mean(),
                mean_net_raw=t.net_raw.mean(), win_x=(w > 0).mean(), day_mean=d.mean(), t_nw=tt, p_one=p,
                net_x_ex_top1pct=w[w < w.quantile(.99)].mean() if len(w) > 50 else np.nan,
                years_pos=f"{(yrs > 0).sum()}/{len(yrs)}", worst_year=yrs.min(), mean_cost=t.cost.mean())
def bh(p, q=0.10):
    p = np.asarray(p, float); n = np.isfinite(p).sum(); o = np.argsort(np.where(np.isfinite(p), p, 9)); ok = np.zeros(len(p), bool)
    th = [q * (i + 1) / n for i in range(n)]; kmax = -1
    for i, j in enumerate(o[:n]):
        if p[j] <= th[i]: kmax = i
    ok[o[:kmax + 1]] = True; return ok
def holm(p, a=0.05):
    p = np.asarray(p, float); n = len(p); o = np.argsort(p); ok = np.zeros(n, bool)
    for i, j in enumerate(o):
        if p[j] <= a / (n - i): ok[j] = True
        else: break
    return ok
