"""Point-in-time feature panel for every trading day t (known at t's close, i.e. before t+1 open),
plus outcomes on t+1.. . Version features.py v1 (2026-12-16)."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
import numpy as np, pandas as pd
from ef import *

def build(a="IWM", b="SPY", closecol="close"):
    df = pair(a, b)
    s = signal_frame(df, closecol)
    A, B = df.filter(like="_a").rename(columns=lambda c: c[:-2]), df.filter(like="_b").rename(columns=lambda c: c[:-2])
    f = s.copy()
    ac, bc = A["adjclose"], B["adjclose"]
    f["rel_tr"] = ac.pct_change() - bc.pct_change()              # dividend-adjusted relative return
    for k in (1, 3, 5, 10, 20, 60):
        f[f"a_r{k}"] = ac / ac.shift(k) - 1; f[f"b_r{k}"] = bc / bc.shift(k) - 1; f[f"rel_r{k}"] = f[f"a_r{k}"] - f[f"b_r{k}"]
    ra, rb = ac.pct_change(), bc.pct_change()
    f["a_vol20"] = ra.rolling(20).std() * np.sqrt(252); f["b_vol20"] = rb.rolling(20).std() * np.sqrt(252)
    f["rel_sd60"] = (ra - rb).rolling(60).std()
    f["rel_z60"] = f["rel_tr"] / f["rel_sd60"].shift(1)
    beta = ra.rolling(60).cov(rb) / rb.rolling(60).var(); f["beta60"] = beta
    f["resid"] = ra - beta.shift(1) * rb
    f["resid_z"] = f["resid"] / (ra - beta.shift(1) * rb).rolling(60).std().shift(1)
    f["corr60"] = ra.rolling(60).corr(rb); f["corr_chg"] = ra.rolling(10).corr(rb) - f["corr60"]
    f["ratio_dev20"] = np.log(ac / bc) - np.log(ac / bc).rolling(20).mean()
    f["a_relvol"] = A["volume"] / A["volume"].rolling(20).mean().shift(1)
    f["b_relvol"] = B["volume"] / B["volume"].rolling(20).mean().shift(1)
    rng = (A["high"] - A["low"]).replace(0, np.nan)
    f["a_clv"] = (A["close"] - A["low"]) / rng                    # close location in day range (0=low)
    f["b_clv"] = (B["close"] - B["low"]) / (B["high"] - B["low"]).replace(0, np.nan)
    f["a_intraday"] = A["close"] / A["open"] - 1; f["a_gap_t"] = A["open"] / A["close"].shift(1) - 1
    tr = pd.concat([A["high"] - A["low"], (A["high"] - A["close"].shift()).abs(), (A["low"] - A["close"].shift()).abs()], axis=1).max(axis=1)
    f["atr14_pct"] = tr.rolling(14).mean() / A["close"]
    f["a_ma200"] = A["close"] / A["close"].rolling(200).mean() - 1; f["b_ma200"] = B["close"] / B["close"].rolling(200).mean() - 1
    f["a_dd252"] = A["close"] / A["close"].rolling(252).max() - 1
    f["a_low20"] = A["close"] / A["low"].rolling(20).min() - 1          # distance from 20d low (support proxy)
    # cross-asset (Yahoo daily closes, known at t close; VIX settles 16:15 ET, before next open)
    def yc(t): return y(t)["close"].reindex(df.index).ffill(limit=3)
    vix = yc("^VIX"); f["vix"] = vix; f["vix_chg"] = vix.diff(); f["vix_r5"] = vix / vix.shift(5) - 1
    try:
        v3 = yc("^VIX3M"); f["vix_term"] = vix / v3
    except Exception: pass
    hyg, ief, lqd, tlt, uup = (y(t)["adjclose"].reindex(df.index).ffill(limit=3) for t in ("HYG", "IEF", "LQD", "TLT", "UUP"))
    f["credit_r5"] = (hyg / ief).pct_change(5); f["credit_r1"] = (hyg / ief).pct_change()
    f["ig_r5"] = (lqd / ief).pct_change(5)
    f["tlt_r1"] = tlt.pct_change(); f["uup_r5"] = uup.pct_change(5)
    rsp, spy = (y(t)["adjclose"].reindex(df.index).ffill(limit=3) for t in ("RSP", "SPY"))
    f["breadth_r1"] = rsp.pct_change() - spy.pct_change()         # equal-weight minus cap-weight (breadth proxy)
    kre = y("KRE")["adjclose"].reindex(df.index).ffill(limit=3); f["kre_rel1"] = kre.pct_change() - spy.pct_change()
    fr = lambda s: pd.read_parquet(RAW / f"fred_{s}.parquet")[s].reindex(df.index).ffill(limit=5)
    # FRED yields for date t are the t close; latest vintage (not revised series, so OK)
    f["y10"] = fr("DGS10"); f["y10_chg5"] = f["y10"].diff(5); f["y2"] = fr("DGS2"); f["y2_chg1"] = f["y2"].diff(); f["y10_chg1"] = f["y10"].diff()
    # calendar
    idx = df.index; f["dow"] = idx.dayofweek; f["month"] = idx.month; f["year"] = idx.year
    mkey = idx.to_period("M"); pos = pd.Series(range(len(idx)), index=idx)
    f["tdays_to_me"] = pos.groupby(mkey).transform("max") - pos            # 0 = last trading day of month
    f["tday_of_m"] = pos - pos.groupby(mkey).transform("min")
    third_fri = [(d.dayofweek == 4) and (15 <= d.day <= 21) for d in idx]; f["opex_day"] = third_fri
    f["opex_week"] = pd.Series([(d - pd.Timedelta(days=d.dayofweek)) for d in idx], index=idx).isin(
        [(d - pd.Timedelta(days=d.dayofweek)) for d, o in zip(idx, third_fri) if o])
    f["nfp_next"] = pd.Series([(n.dayofweek == 4 and n.day <= 7) for n in idx.to_series().shift(-1).fillna(idx[-1])], index=idx)  # approx rule
    jun = (idx.month == 6); lastfri = pd.Series(False, index=idx)
    for yy in sorted(set(idx.year)):
        c = idx[(idx.year == yy) & jun & (idx.dayofweek == 4)]
        if len(c): lastfri[c.max()] = True
    f["recon_day"] = lastfri; f["recon_window"] = pd.Series(idx, index=idx).apply(lambda d: d.month == 6 and d.day >= 15)
    f["qend"] = (f["tdays_to_me"] <= 2) & idx.month.isin([3, 6, 9, 12])
    # outcomes (t+1 onward), IWM
    n1 = A.shift(-1)
    f["mfe"] = n1["high"] / n1["open"] - 1; f["mae"] = n1["low"] / n1["open"] - 1
    for k in (1, 3, 5, 10):  # hold from t+1 open to t+k close (total return incl. dividends via adjclose ratio)
        f[f"o_c{k}"] = (A["adjclose"].shift(-k) / A["adjclose"].shift(-1)) * (n1["close"] / n1["open"]) - 1
        f[f"spy_o_c{k}"] = (B["adjclose"].shift(-k) / B["adjclose"].shift(-1)) * (B.shift(-1)["close"] / B.shift(-1)["open"]) - 1
    f["next_absret"] = (A["adjclose"].shift(-1) / A["adjclose"] - 1).abs()
    f["part"] = [part_of(d) for d in idx]
    return f

if __name__ == "__main__":
    F = build(); F.to_parquet(RAW / "features_IWM_SPY.parquet"); print(F.shape, F.index.min(), F.index.max())
    print(F[["rel", "vix", "credit_r5", "y10", "a_relvol", "o_c5"]].describe().T.round(4))
