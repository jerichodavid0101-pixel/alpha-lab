"""EF-013-R01: reproduce the 35 reported 2025-2026 trades (exposed period). Several price conventions."""
import sys, json; sys.path.insert(0, __file__.rsplit("/", 1)[0])
import pandas as pd, numpy as np
from ef import *
res = {}; journals = {}
variants = {"yahoo_raw": (pair(src="yahoo"), "close"), "yahoo_adj": (pair(src="yahoo"), "adjclose"),
            "massive_raw": (pair(src="raw"), "close"), "massive_adj": (pair(src="adj"), "close")}
for name, (df, cc) in variants.items():
    s = signal_frame(df, cc); t = trades(s)
    for yr in (2025, 2026):
        tt = t[(t.index.year == yr)]
        m = metrics(tt["net"]); res[f"{name}_{yr}"] = m
        print(f"{name:12s} {yr}: {fmt(m)}")
    journals[name] = t[t.index >= "2025-01-01"]
J = journals["yahoo_raw"]
print("\nyahoo_raw 2025-2026 trades:")
print((J[["ret_a", "ret_b", "rel", "trade_date", "gap", "oc", "net"]].assign(**{c: J[c] * 100 for c in ["ret_a", "ret_b", "rel", "gap", "oc", "net"]})).round(3).to_string())
# Differences between conventions
sets = {k: set(v.index) for k, v in journals.items()}
for k in sets:
    print(k, "n", len(sets[k]), "only-in-this vs yahoo_raw:", sorted(d.date().isoformat() for d in sets[k] - sets["yahoo_raw"]), "missing:", sorted(d.date().isoformat() for d in sets["yahoo_raw"] - sets[k]))
# compare open/close between yahoo and massive
a = pair(src="yahoo"); b = pair(src="raw"); jj = a.join(b, rsuffix="_m", how="inner"); jj = jj[jj.index >= "2017-01-01"]
for c in ["open_a", "close_a", "open_b", "close_b"]:
    d = (jj[c] / jj[c + "_m"] - 1).abs(); print(f"yahoo vs massive {c}: days |diff|>5bp: {(d > 5e-4).sum()} of {len(d)}, max {d.max()*1e4:.1f} bp on {d.idxmax().date()}")
json.dump(res, open(ROOT / "results" / "R01_reproduction.json", "w"), indent=1, default=float)
J.to_csv(ROOT / "results" / "R01_trades_2025_2026_yahoo_raw.csv")
