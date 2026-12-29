"""E059: quality composite of E054/E055/E057 signals (H064). Rules in prereg.md."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def signal_from(script):
    """Run an ingredient experiment's signal-building code (everything before its portfolio block) and return G."""
    src = (ROOT / script).read_text()
    src = src[: src.index("base = (cl >= 5)")]
    ns = {"__file__": str(ROOT / script), "__name__": "ingredient"}
    exec(compile(src, script, "exec"), ns)
    return ns


ns54 = signal_from("experiments/E054_net_issuance/run.py")
ns55 = signal_from("experiments/E055_asset_growth/run.py")
ns57 = signal_from("experiments/E057_gross_profitability/run.py")
px, cl, dv, fwd = ns54["px"], ns54["cl"], ns54["dv"], ns54["fwd"]
iss = ns54["G"].reindex(index=px.index, columns=px.columns)
ag = ns55["G"].reindex(index=px.index, columns=px.columns)
gpa = -ns57["G"].reindex(index=px.index, columns=px.columns)   # E057 stored -GP/A

# portfolio machinery copied from E054
src = (ROOT / "experiments/E054_net_issuance/run.py").read_text()
mach = src[src.index("base = (cl >= 5)"): src.index("res = {}")]
ns = dict(ns54)
exec(compile(mach, "E054-machinery", "exec"), ns)
base, dec, drank, w_of, leg, summarize = ns["base"], ns["dec"], ns["drank"], ns["w_of"], ns["leg"], ns["summarize"]

res = {}
for k, (need, univ) in {"V1": (2, dec >= 2), "V3_all3": (3, dec >= 2), "V4": (2, drank <= 500)}.items():
    e = base & univ
    r1 = (-iss).where(e).rank(axis=1, pct=True)
    r2 = (-ag).where(e).rank(axis=1, pct=True)
    r3 = gpa.where(e).rank(axis=1, pct=True)
    stack = np.stack([r1.values, r2.values, r3.values])
    cnt = np.isfinite(stack).sum(axis=0)
    comp = pd.DataFrame(np.nanmean(np.where(np.isfinite(stack), stack, np.nan), axis=0), index=px.index, columns=px.columns)
    comp = comp.where(cnt >= need)
    q = comp.rank(axis=1, pct=True)
    wL, wS = w_of(q > 0.9), w_of(q <= 0.1)
    rL, tL = leg(wL); rS, tS = leg(wS)
    act = (wL.sum(axis=1) > 0) & (wS.sum(axis=1) > 0)
    act = act & (act.index >= "2011-08-31")
    nL = (wL > 0).sum(axis=1)
    res[k] = ns["summarize"](rL - rS, tL + tS, act, k, nL)
    if k == "V1":
        res["V2_long_only"] = summarize(rL, tL, act, "V2", nL)
        res["corr_ingredients"] = pd.DataFrame({"iss": r1.stack(), "ag": r2.stack(), "gpa": r3.stack()}).corr().round(3).to_dict()
print(res["corr_ingredients"])
(ROOT / "results" / "E059.json").write_text(json.dumps(res, indent=1))
