"""Shared experiment harness: ledger rows, partition stats, controls."""
import sys, csv, json; sys.path.insert(0, __file__.rsplit("/", 1)[0])
import numpy as np, pandas as pd
from datetime import datetime, timezone
from ef import *
F = pd.read_parquet(RAW / "features_IWM_SPY.parquet")
LEDGER = ROOT / "EXPERIMENT_LEDGER.csv"
COLS = ["exp_id", "family", "version", "description", "partition", "n", "trades_per_year", "win", "gross_mean", "net_mean_10bp",
        "median", "avg_win", "avg_loss", "payoff", "pf", "maxdd", "max_consec_loss", "t", "sharpe_ann", "worst", "es5",
        "ci90_lo", "ci90_hi", "net_20bp", "net_ex_top3", "excess_vs_uncond", "excess_vs_matched", "status", "run_utc"]
PYEARS = {k: years_between(max(pd.Timestamp(a), F.index.min()), min(pd.Timestamp(b), F.index.max())) for k, (a, b) in PART.items() if k != "FWD"}

def uncond(ret="oc", part=None):
    x = F if part is None else F[F.part == part]
    return x[ret].mean()

def matched(mask, ret="oc", part=None, key="ret_b", q=10):
    """Mean outcome on non-signal days in the same decile of `key` (default SPY same-day return), weighted like the signal days."""
    x = F if part is None else F[F.part == part]
    dec = pd.qcut(F[key], q, labels=False, duplicates="drop").reindex(x.index)
    sig = mask.reindex(x.index).fillna(False)
    ctrl = x[~sig].groupby(dec[~sig])[ret].mean()
    w = dec[sig].value_counts(normalize=True)
    return float((w * ctrl.reindex(w.index)).sum())

def evaluate(mask, ret="oc", cost=0.001, parts=("DEV", "VAL", "HOLD", "EXPOSED"), cost_mult=1.0):
    """mask: boolean Series on signal dates. ret: outcome column (decimal, gross). cost_mult=2 for pair trades."""
    res = {}
    for p in parts:
        sel = mask.reindex(F.index).fillna(False) & (F.part == p)
        g = F.loc[sel, ret].dropna(); net = g - cost * cost_mult
        m = metrics(net, PYEARS[p]); m["gross_mean"] = float(g.mean()) if len(g) else np.nan
        if len(g) >= 5:
            m["ci90"] = boot_ci(net, n=3000, seed=1); m["ci90"] = tuple(np.percentile(
                [net.sample(len(net), replace=True, random_state=i).mean() for i in range(2000)], [5, 95]))
            m["net_20bp"] = float((g - 0.002 * cost_mult).mean())
            m["net_ex_top3"] = float(net.drop(net.nlargest(3).index).mean())
            m["excess_vs_uncond"] = float(g.mean() - uncond(ret, p)) if ret in F else np.nan
            m["excess_vs_matched"] = float(g.mean() - matched(mask, ret, p)) if ret in F else np.nan
            byyr = net.groupby(net.index.year).sum(); m["max_year_share"] = float(byyr.max() / net.sum()) if net.sum() > 0 else np.nan
        res[p] = m
    return res

def log(exp_id, family, version, desc, res, status=""):
    new = not LEDGER.exists()
    with LEDGER.open("a", newline="") as f:
        w = csv.writer(f)
        if new: w.writerow(COLS)
        for p, m in res.items():
            if m.get("n", 0) == 0: w.writerow([exp_id, family, version, desc, p, 0] + [""] * (len(COLS) - 8) + [status, datetime.now(timezone.utc).isoformat(timespec="seconds")]); continue
            ci = m.get("ci90", (np.nan, np.nan))
            row = [exp_id, family, version, desc, p, m["n"], m.get("trades_per_year"), m["win"], m["gross_mean"], m["mean"], m["median"], m["avg_win"],
                   m["avg_loss"], m["payoff"], m["pf"], m["maxdd"], m["max_consec_loss"], m["t"], m.get("sharpe_ann_daily"), m["worst"], m["es5"],
                   ci[0], ci[1], m.get("net_20bp"), m.get("net_ex_top3"), m.get("excess_vs_uncond"), m.get("excess_vs_matched"), status,
                   datetime.now(timezone.utc).isoformat(timespec="seconds")]
            w.writerow([round(v, 6) if isinstance(v, float) else v for v in row])

def show(tag, res):
    for p, m in res.items():
        if m.get("n", 0) == 0: print(f"{tag:28s} {p:7s} n 0"); continue
        ci = m.get("ci90", (np.nan, np.nan))
        print(f"{tag:28s} {p:7s} n {m['n']:4d} ({m.get('trades_per_year',0):5.1f}/y) win {m['win']:.0%} net {m['mean']*100:+.3f}% t {m['t']:5.2f} "
              f"CI90 [{ci[0]*100:+.2f},{ci[1]*100:+.2f}] PF {m['pf']:.2f} DD {m['maxdd']*100:.1f}% xs_unc {m.get('excess_vs_uncond',np.nan)*100:+.3f} xs_match {m.get('excess_vs_matched',np.nan)*100:+.3f} ex3 {m.get('net_ex_top3',np.nan)*100:+.3f}")
