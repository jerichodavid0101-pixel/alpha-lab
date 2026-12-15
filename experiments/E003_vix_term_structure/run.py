"""E003: VIX term-structure regime timing. Rules frozen in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from lab import data, evaluate as ev  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "results"


def alpha(y: pd.Series, X: pd.DataFrame):
    d = pd.concat([y.rename("y"), X], axis=1, sort=True).dropna()
    f = sm.OLS(d["y"], sm.add_constant(d.drop(columns="y"))).fit(cov_type="HAC", cov_kwds={"maxlags": 10})
    return {"alpha_ann": float(f.params["const"] * 252), "t": float(f.tvalues["const"]),
            "betas": {k: float(v) for k, v in f.params.drop("const").items()}}


def main():
    vix = data.yahoo("^VIX", "1990-01-01")["close"]
    v3 = data.yahoo("^VIX3M", "1990-01-01")["close"]
    spy = data.yahoo("SPY", "1993-01-01")["adjclose"]
    df = pd.concat({"vix": vix, "v3": v3, "spy": spy}, axis=1).dropna()
    df = ev.discovery(df)
    r = df["spy"].pct_change()
    R = df["vix"] / df["v3"]
    rv = r.rolling(21).std() * np.sqrt(252)
    w_vm = (0.15 / rv).clip(upper=1.0).fillna(0)
    vm = ev.evaluate(w_vm, r, cost_bps=2.0)
    bh = r.loc[vm["net"].index]
    out = {"sample": [str(df.index[0].date()), str(df.index[-1].date())],
           "buy_hold": ev.summarize(bh), "vol_managed": vm["stats_net"],
           "frac_backwardation": float((R >= 1).mean())}
    rules = {"V1": (R < 1.0).astype(float), "V2": (R < 0.9).astype(float), "V3": (R < 1.1).astype(float),
             "V4": ((1.1 - R) / 0.2).clip(0, 1)}
    ntr = ev.n_trials_so_far() + 4
    for k, w in rules.items():
        res = ev.evaluate(w, r, cost_bps=2.0, n_trials=ntr)
        net = res["net"]
        o = {"net2": res["stats_net"], "net5_sharpe": ev.evaluate(w, r, cost_bps=5.0)["stats_net"]["sharpe"],
             "breakeven_bps": ev.breakeven_cost_bps(res["gross"], res["turnover"]),
             "alpha_vs_spy": alpha(net, r.rename("spy").to_frame()),
             "spanning_vs_spy_vm": alpha(net, pd.concat([r.rename("spy"), vm["net"].rename("vm")], axis=1)),
             "alpha_2015_2022": alpha(net.loc["2015":], r.loc["2015":].rename("spy").to_frame()),
             "alpha_2008_2014": alpha(net.loc[:"2014"], r.loc[:"2014"].rename("spy").to_frame())}
        ex = ~net.index.year.isin([2008, 2020])
        o["sharpe_ex_2008_2020"] = float(net[ex].mean() / net[ex].std() * np.sqrt(252))
        o["bh_sharpe_ex_2008_2020"] = float(bh[ex[: len(bh)] if len(ex) == len(bh) else ~bh.index.year.isin([2008, 2020])].mean()
                                            / bh[~bh.index.year.isin([2008, 2020])].std() * np.sqrt(252))
        if k == "V1":
            wd = w.shift(1).fillna(0)
            rd = ev.evaluate(wd, r, cost_bps=2.0)
            o["delayed"] = {"net2": rd["stats_net"], "alpha_vs_spy": alpha(rd["net"], r.rename("spy").to_frame())}
        out[k] = o
    return out


if __name__ == "__main__":
    res = main()
    OUT.mkdir(exist_ok=True)
    (OUT / "E003.json").write_text(json.dumps(res, indent=1, default=str))
    print("sample", res["sample"], "backwardation frac", round(res["frac_backwardation"], 3))
    print("BH:", ev.fmt(res["buy_hold"])); print("VM:", ev.fmt(res["vol_managed"]))
    for k in ["V1", "V2", "V3", "V4"]:
        o = res[k]
        print(f"{k}: {ev.fmt(o['net2'])} s5={o['net5_sharpe']:.2f} be={o['breakeven_bps']:.0f}")
        print(f"    alpha={o['alpha_vs_spy']['alpha_ann']:.3f} t={o['alpha_vs_spy']['t']:.2f} | span t={o['spanning_vs_spy_vm']['t']:.2f} "
              f"| 15-22 t={o['alpha_2015_2022']['t']:.2f} | 08-14 t={o['alpha_2008_2014']['t']:.2f} | exCrash S={o['sharpe_ex_2008_2020']:.2f} vs BH {o['bh_sharpe_ex_2008_2020']:.2f}")
        if "delayed" in o:
            print(f"    delayed: {ev.fmt(o['delayed']['net2'])} alpha t={o['delayed']['alpha_vs_spy']['t']:.2f}")
