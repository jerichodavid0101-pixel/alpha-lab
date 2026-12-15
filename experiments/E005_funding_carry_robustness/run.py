"""E005: robustness of funding carry (E004 V1). Criteria frozen in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lab import data, evaluate as ev  # noqa: E402
import lab.evaluate as _e  # noqa: E402
_e.TRADING_DAYS = 365
import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location("e004run", ROOT / "experiments" / "E004_crypto_funding_carry" / "run.py")
_m4 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_m4)
load = _m4.load  # E004 loader (same alignment)

UNIV = "BTC ETH BNB XRP ADA LTC LINK BCH EOS TRX XLM ETC DOT DOGE SOL".split()


def sim_pair(d: pd.DataFrame, rebalance: str | None, cost_bps: float) -> pd.Series:
    """Explicit NAV simulation of long spot / short perp, start NAV 1, legs 0.5 each."""
    rs = d["spot"].pct_change(); rp = d["perp"].pct_change(); F = d["F_bar"]
    nav, S, P = 1.0, 0.5, 0.5
    out = []
    for i, t in enumerate(d.index):
        if i == 0:
            nav -= cost_bps / 1e4 * (S + P); out.append((t, 0.0)); prev = nav; continue
        pnl = S * rs.iloc[i] - P * (rp.iloc[i] - F.iloc[i])
        nav += pnl; S *= 1 + rs.iloc[i]; P *= 1 + rp.iloc[i]
        if rebalance == "W" and t.dayofweek == 0:
            tS, tP = 0.5 * nav, 0.5 * nav
            nav -= cost_bps / 1e4 * (abs(tS - S) + abs(tP - P)); S, P = tS, tP
        out.append((t, nav / prev - 1)); prev = nav
    return pd.Series(dict(out))


def stats(r):
    s = ev.summarize(r)
    return {k: s[k] for k in ["start", "end", "cagr", "ann_vol", "sharpe", "nw_t", "max_dd"]}


def main():
    res = {}
    # R1 broad universe, daily-reset equal weight among available coins (E004-style weights), 2020-07..
    pair = {}
    for c in UNIV:
        try:
            d = load(c + "USDT")
        except Exception as e:
            print("skip", c, e); continue
        if d.index[0] > pd.Timestamp("2020-06-30"):
            print("late", c, d.index[0].date()); continue
        pair[c] = d["spot"].pct_change() - (d["perp"].pct_change() - d["F_bar"])
    P = pd.DataFrame(pair).loc["2020-07-01":]
    r1 = 0.5 * P.mean(axis=1, skipna=True)  # gross 1 per coin-pair, equal weight; legs reset daily (no cost: see R2)
    res["R1"] = {"coins": list(P.columns), "stats": stats(r1),
                 "by_year": {str(y): float((1 + g).prod() - 1) for y, g in r1.groupby(r1.index.year)},
                 "per_coin_ann_carry": {c: float(0.5 * P[c].mean() * 365) for c in P.columns}}
    # R2 explicit weekly rebalance BTC+ETH
    for cb in [7.5, 15.0]:
        legs = [sim_pair(load(c), "W", cb) for c in ["BTCUSDT", "ETHUSDT"]]
        r2 = pd.concat(legs, axis=1).mean(axis=1)
        res[f"R2_{cb}"] = {"stats": stats(r2), "by_year": {str(y): float((1 + g).prod() - 1) for y, g in r2.groupby(r2.index.year)}}
    # R3 CME basis proxy (indicative)
    spot = data.yahoo("BTC-USD", "2017-01-01")["close"]; fut = data.yahoo("BTC=F", "2017-01-01")["close"]
    df = ev.discovery(pd.concat({"s": spot, "f": fut}, axis=1, sort=True).dropna())
    r3 = 0.5 * (df["s"].pct_change() - df["f"].pct_change())
    basis = (df["f"] / df["s"] - 1)
    res["R3"] = {"stats": stats(r3.loc["2018":]), "mean_basis_pct": float(basis.mean() * 100),
                 "note": "continuous front-month splice; roll gaps counted as P&L, biases carry down"}
    # R4 post-peak vs T-bills
    tb = data.fred("DTB3") / 100
    r_btceth = 0.5 * P[["BTC", "ETH"]].mean(axis=1)
    for name, (a, b) in {"2022": ("2022-01-01", "2022-12-31"), "post_peak": ("2021-07-01", "2022-12-31")}.items():
        seg = r_btceth.loc[a:b]; segu = r1.loc[a:b]
        tbr = float((1 + tb.loc[a:b].ffill().mean() / 360) ** ((pd.Timestamp(b) - pd.Timestamp(a)).days) - 1)
        res[f"R4_{name}"] = {"btceth_return": float((1 + seg).prod() - 1), "universe_return": float((1 + segu).prod() - 1),
                              "tbill_return": tbr}
    return res


if __name__ == "__main__":
    res = main()
    (ROOT / "results" / "E005.json").write_text(json.dumps(res, indent=1, default=str))
    for k, v in res.items():
        print(k, json.dumps(v, default=str)[:600])
