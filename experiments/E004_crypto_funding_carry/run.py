"""E004: crypto perp funding carry. Rules frozen in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from lab import data, evaluate as ev  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "results"
COINS = ["BTCUSDT", "ETHUSDT"]
ev.TRADING_DAYS = 365  # crypto trades every day
import lab.evaluate as _e; _e.TRADING_DAYS = 365


def load(c):
    s = data.binance_monthly("spot_1d", c, "2020-01")["close"]
    p = data.binance_monthly("perp_1d", c, "2020-01")["close"]
    f = data.binance_monthly("funding", c, "2020-01")["last_funding_rate"]
    # funding prints at 00/08/16 UTC; assign print at exactly 00:00 of day d to day d's return (d-1 00:00, d 00:00]
    fd = f.copy(); fd.index = (fd.index - pd.Timedelta(seconds=1)).tz_localize(None).normalize() + pd.Timedelta(days=1)
    F = fd.groupby(level=0).sum()
    df = pd.concat({"spot": s, "perp": p, "F": F}, axis=1, sort=True).dropna()
    # bar index = open time 00:00 of day d; close at 24:00. Return of bar d covers (d 00:00, d+1 00:00],
    # funding paid over that interval = prints at d 08:00, d 16:00, d+1 00:00 -> F labeled d+1. Shift to align.
    df["F_bar"] = df["F"].shift(-1)
    df = df.dropna()
    return df


def main():
    rets, fund = {}, {}
    for c in COINS:
        d = load(c)
        rets[f"{c}_spot"] = d["spot"].pct_change()
        rets[f"{c}_perp"] = d["perp"].pct_change() - d["F_bar"]
        fund[c] = d["F_bar"]
    R = pd.DataFrame(rets).dropna()
    F = pd.DataFrame(fund).reindex(R.index)
    # signal known at close of bar d: funding through end of bar d = F_bar of d (paid by bar end)
    F3 = F.rolling(3).mean() / 3  # mean per 8h print
    out = {"sample": [str(R.index[0].date()), str(R.index[-1].date())],
           "mean_funding_ann": {c: float(F[c].mean() * 365) for c in COINS},
           "frac_days_negative_funding": {c: float((F[c] < 0).mean()) for c in COINS}}
    def carry_w(mask):
        w = pd.DataFrame(0.0, index=R.index, columns=R.columns)
        for c in COINS:
            m = mask[c].astype(float)
            w[f"{c}_spot"] = 0.25 * m; w[f"{c}_perp"] = -0.25 * m
        return w
    rules = {"V1": carry_w(pd.DataFrame(True, index=R.index, columns=COINS)),
             "V2": carry_w(F3 > 0), "V3": carry_w(F3 > 0.0001)}
    v4 = pd.DataFrame(0.0, index=R.index, columns=R.columns)
    for c in COINS:
        thr = F3[c].expanding(90).quantile(0.8)
        v4[f"{c}_spot"] = np.where(F3[c] > thr, -0.5, 0.0)
    rules["V4"] = v4
    ntr = ev.n_trials_so_far() + 4
    for k, w in rules.items():
        r = ev.evaluate(w, R, cost_bps=7.5, n_trials=ntr)
        r15 = ev.evaluate(w, R, cost_bps=15.0)
        net = r["net"]
        out[k] = {"net": r["stats_net"], "net15_sharpe": r15["stats_net"]["sharpe"],
                  "breakeven_bps": ev.breakeven_cost_bps(r["gross"], r["turnover"]),
                  "by_year_net_return": {str(y): float((1 + g).prod() - 1) for y, g in net.groupby(net.index.year)},
                  "worst_day": float(net.min()), "time_in_market": float((w.abs().sum(axis=1) > 0).mean())}
    return out


if __name__ == "__main__":
    res = main()
    OUT.mkdir(exist_ok=True)
    (OUT / "E004.json").write_text(json.dumps(res, indent=1, default=str))
    print(res["sample"], "mean funding ann", res["mean_funding_ann"], "neg frac", res["frac_days_negative_funding"])
    for k in ["V1", "V2", "V3", "V4"]:
        o = res[k]
        print(f"{k}: {ev.fmt(o['net'])} s15={o['net15_sharpe']:.2f} be={o['breakeven_bps']:.0f} worst={o['worst_day']:.4f} tim={o['time_in_market']:.2f}")
        print("    years:", {a: round(b, 4) for a, b in o["by_year_net_return"].items()})
