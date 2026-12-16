"""EF-013-E01: intraday anatomy of baseline V1.0 trades, 2017-2026 (Massive 1-min, regular session).
Fixed rule; descriptive. Entry/exit timing variants are logged as trials but cannot be selected here because
2019+ overlaps HOLD (already opened for V1.0) — any intraday rule needs forward validation."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lib_exp import *
M = pd.read_parquet(RAW / "massive_min_IWM.parquet"); S = pd.read_parquet(RAW / "massive_min_SPY.parquet")
M["d"] = M.index.tz_localize(None).normalize(); S["d"] = S.index.tz_localize(None).normalize()
M["hm"] = M.index.strftime("%H:%M"); S["hm"] = S.index.strftime("%H:%M")
def px(df, d, hm, field="close"):
    x = df[(df.d == d) & (df.hm <= hm)]
    return x[field].iloc[-1] if len(x) else np.nan
grp = {d: g for d, g in M.groupby("d")}; grpS = {d: g for d, g in S.groupby("d")}
base = (F.rel <= -0.01) & (F.index >= "2017-01-03")
rows = []
for sd, r in F[base].iterrows():
    td = r.trade_date
    if td not in grp: continue
    g = grp[td].set_index("hm"); gs = grpS.get(td)
    o = g["open"].iloc[0]; c = g["close"].iloc[-1]
    def at(h): 
        x = g.loc[g.index <= h, "close"]; return x.iloc[-1] if len(x) else np.nan
    row = dict(signal=sd, trade=td, day_open_daily=F.shift(-1).loc[sd, "oc"] if False else np.nan, open1m=o, close1m=c,
               gap=r.gap, oc_daily=r.oc)
    for h in ["09:34", "09:44", "09:59", "10:29", "11:59", "14:59"]:
        row[f"r_open_to_{h}"] = at(h) / o - 1; row[f"r_{h}_to_close"] = c / at(h) - 1
    f30 = g.loc[g.index <= "09:59"]; row["low30"] = f30["low"].min() / o - 1
    row["stab_entry"] = (c / at("09:59") - 1) if at("09:59") > f30["low"].min() * 1.002 else np.nan  # entry 10:00 only if >0.2% off 30-min low
    row["first_hour_up"] = at("10:29") > o
    row["t_low"] = g["low"].idxmin(); row["t_high"] = g["high"].idxmax()
    row["mfe"] = g["high"].max() / o - 1; row["mae"] = g["low"].min() / o - 1
    row["mae_before_mfe"] = row["t_low"] < row["t_high"]
    last = g.loc[g.index >= "15:00"]; row["final_hour_vol_share"] = last["volume"].sum() / g["volume"].sum()
    if gs is not None:
        gs = gs.set_index("hm"); row["spy_oc_1m"] = gs["close"].iloc[-1] / gs["open"].iloc[0] - 1
    rows.append(row)
X = pd.DataFrame(rows).set_index("signal"); X.to_csv(ROOT / "results" / "E01_intraday_trades.csv")
out = []; P = lambda s: (print(s), out.append(s))
P(f"n trades with minute data: {len(X)} ({X.index.min().date()} – {X.index.max().date()})")
P(f"daily o->c vs 1-min first-open->last-close: mean {X.oc_daily.mean()*100:+.3f}% vs {(X.close1m/X.open1m-1).mean()*100:+.3f}% ; median |diff| {((X.close1m/X.open1m-1)-X.oc_daily).abs().median()*1e4:.1f} bp")
P(f"overnight gap (signal close -> next open) mean {X.gap.mean()*100:+.3f}%  win {(X.gap>0).mean():.0%}")
for h in ["09:34", "09:44", "09:59", "10:29", "11:59", "14:59"]:
    a = X[f"r_open_to_{h}"]; b = X[f"r_{h}_to_close"]
    P(f"open->{h}: mean {a.mean()*100:+.3f}% ({(a>0).mean():.0%} up) | entry {h}->close net10bp: mean {(b-0.001).mean()*100:+.3f}% t {metrics(b-0.001)['t']:.2f}")
s = X.stab_entry.dropna(); P(f"stabilisation entry (10:00 only if >0.2% above first-30m low): n {len(s)} mean net {(s-0.001).mean()*100:+.3f}% t {metrics(s-0.001)['t']:.2f}")
P(f"MFE mean {X.mfe.mean()*100:+.2f}%  MAE mean {X.mae.mean()*100:+.2f}%  low printed before high in {X.mae_before_mfe.mean():.0%} of trades")
P(f"time of day low (share before 10:30): {(X.t_low <= '10:29').mean():.0%}; high after 15:00: {(X.t_high >= '15:00').mean():.0%}")
P(f"pair (IWM-SPY) o->c on trade day: mean {(X.close1m/X.open1m-1 - X.spy_oc_1m).mean()*100:+.3f}%")
by = (X.close1m / X.open1m - 1 - 0.001).groupby(pd.to_datetime(X.index).year).agg(["count", "mean"]); P(by.round(4).to_string())
# stops / targets with true intrabar order (minute path)
for sl, tp in [(0.005, None), (0.01, None), (0.015, None), (None, 0.01), (0.01, 0.02), (0.0075, 0.015)]:
    res = []
    for _, r in X.iterrows():
        g = grp[r.trade].reset_index(); o = g["open"].iloc[0]; outv = g["close"].iloc[-1] / o - 1
        for _, b in g.iterrows():
            if sl and b["low"] <= o * (1 - sl): outv = min(b["open"] / o - 1, -sl); break   # gap-through filled at bar open
            if tp and b["high"] >= o * (1 + tp): outv = tp; break
        res.append(outv)
    res = pd.Series(res) - 0.001; P(f"minute-path stop {sl} target {tp}: mean net {res.mean()*100:+.3f}% win {(res>0).mean():.0%} worst {res.min()*100:+.2f}%")
open(ROOT / "results" / "E01_intraday.md", "w").write("\n".join(out) + "\n")
