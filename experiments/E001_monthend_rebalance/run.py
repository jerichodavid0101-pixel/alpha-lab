"""E001: month-end stock/bond rebalancing reversal. See prereg.md (rules frozen there)."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from lab import data, evaluate as ev  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "results"


def month_info(idx: pd.DatetimeIndex) -> pd.DataFrame:
    s = pd.Series(idx, index=idx)
    per = idx.to_period("M")
    pos_from_end = s.groupby(per).cumcount(ascending=False)  # 0 = last trading day
    pos_from_start = s.groupby(per).cumcount()                # 0 = first trading day
    return pd.DataFrame({"per": per, "k_end": pos_from_end.values, "k_start": pos_from_start.values}, index=idx)


def build_weights(px: pd.DataFrame, eq: str, bd: str, variant: str, entry_lag: int = 0) -> pd.DataFrame:
    px = px[[eq, bd]].dropna()
    mi = month_info(px.index)
    # previous month-end close for each day
    last_close = px[mi["k_end"] == 0]
    prev_me = last_close.shift(1).reindex(px.index, method=None)
    prev_me = last_close.reindex(px.index).shift(0)
    prev_me = last_close.copy(); prev_me.index = prev_me.index.to_period("M") + 1
    base = prev_me.reindex(mi["per"]).set_axis(px.index)
    mtd = px / base - 1
    D = (mtd[eq] - mtd[bd])
    sig_day = mi["k_end"] == 3 + 0  # L-3
    w = pd.DataFrame(0.0, index=px.index, columns=[eq, bd])
    rets = px.pct_change()
    vol = rets.rolling(60).std()
    ratio = (vol[eq] / vol[bd]).clip(0.5, 2.0)
    absD_hist = []
    dates = list(px.index)
    pos = {d: i for i, d in enumerate(dates)}
    for t0 in px.index[sig_day]:
        d = D.loc[t0]
        if not np.isfinite(d) or d == 0:
            continue
        if variant == "V3":
            thr = np.percentile(absD_hist, 67) if len(absD_hist) >= 24 else None
            absD_hist.append(abs(d))
            if thr is None or abs(d) <= thr:
                continue
        else:
            absD_hist.append(abs(d))
        s = -np.sign(d)
        i0 = pos[t0] + entry_lag
        # holding: weights set at day i (close) earn day i+1. Hold L-2..L+1 => set on L-3..L ; V2 => L-3..L-1
        n_hold_set = 3 if variant == "V2" else 4
        n_hold_set -= entry_lag
        for j in range(i0, min(i0 + n_hold_set, len(dates))):
            bw = ratio.iloc[j] if variant == "V4" and np.isfinite(ratio.iloc[j]) else 1.0
            w.iloc[j] = [s, -s * bw]
    return w


def run(eq="SPY", bd="TLT", start="1990-01-01", tag="primary"):
    px = data.yahoo_panel([eq, bd], start=start).dropna()
    rets = px.pct_change()
    ntr = ev.n_trials_so_far() + 4
    out = {}
    for v in ["V1", "V2", "V3", "V4"]:
        w = build_weights(px, eq, bd, v)
        r = ev.evaluate(w, rets, cost_bps=2.0, n_trials=ntr,
                        subperiods=[("2002-01-01", "2012-12-31"), ("2013-01-01", "2022-12-31")])
        r5 = ev.evaluate(w, rets, cost_bps=5.0)
        ev_ret = r["net"][w.shift(1).reindex(r["net"].index).abs().sum(axis=1) > 0]
        per = ev_ret.groupby(ev_ret.index.to_period("M")).sum()
        halves = {h: (per[str(a):str(b)].mean(), per[str(a):str(b)].mean() / per[str(a):str(b)].std() * np.sqrt(len(per[str(a):str(b)])))
                  for h, (a, b) in {"first": (per.index.min(), "2012-12"), "second": ("2013-01", "2022-12")}.items()}
        out[v] = {"net2": r["stats_net"], "net5": r5["stats_net"], "gross": r["stats_gross"],
                  "breakeven_bps": ev.breakeven_cost_bps(r["gross"], r["turnover"]),
                  "n_events": int(len(per)), "mean_event_net": float(per.mean()),
                  "event_t": float(per.mean() / per.std() * np.sqrt(len(per))),
                  "halves_event_mean_t": {k: [float(a), float(b)] for k, (a, b) in halves.items()},
                  "subperiods": r["subperiods"]}
    wl = build_weights(px, eq, bd, "V1", entry_lag=1)
    rl = ev.evaluate(wl, rets, cost_bps=2.0)
    out["V1_delayed_entry"] = {"net2": rl["stats_net"], "breakeven_bps": ev.breakeven_cost_bps(rl["gross"], rl["turnover"])}
    # quarter-end split for V1 (descriptive)
    w1 = build_weights(px, eq, bd, "V1"); r1 = ev.evaluate(w1, rets, cost_bps=2.0)
    act = r1["net"][w1.shift(1).reindex(r1["net"].index).abs().sum(axis=1) > 0]
    pm = act.groupby(act.index.to_period("M")).sum()
    # event month = month of signal; events spanning into next month day1 are grouped by that day, so use month of most days
    out["V1_qe_vs_other"] = {"qe_mean": float(pm[pm.index.month.isin([3, 6, 9, 12])].mean()),
                             "other_mean": float(pm[~pm.index.month.isin([3, 6, 9, 12])].mean())}
    return out


if __name__ == "__main__":
    res = {"primary_SPY_TLT": run(), "robust_VFINX_VUSTX": run("VFINX", "VUSTX", tag="ext"),
           "robust_SPY_IEF": run("SPY", "IEF")}
    OUT.mkdir(exist_ok=True)
    (OUT / "E001.json").write_text(json.dumps(res, indent=1, default=str))
    for k, d in res.items():
        print("==", k)
        for v, s in d.items():
            if "net2" in s:
                print(f"  {v}: {ev.fmt(s['net2'])} | be={s['breakeven_bps']:.1f}bps", end="")
                if "event_t" in s:
                    print(f" | events={s['n_events']} mean={s['mean_event_net']*1e4:.1f}bp t={s['event_t']:.2f} halves={s['halves_event_mean_t']}")
                else:
                    print()
            else:
                print(" ", v, s)
