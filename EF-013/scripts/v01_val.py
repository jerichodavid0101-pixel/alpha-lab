"""EF-013-V01: single VAL (2013-2018) look for frozen candidates C1, C2."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from criteria import *
base = F.rel <= -0.01
cands = {"EF013-V2.0-C1": base & (F.ret_b <= -0.01), "EF013-V2.0-C2": base & (F.ret_b <= -0.01) & (F.vix >= 25)}
for k, m in cands.items():
    r, c = check(m, "VAL"); show(k, {"VAL": r}); log(k, "VAL", "frozen", k, {"VAL": r}, "PASS" if all(c.values()) else "FAIL")
    print("   ", c)
    g = F.loc[m & (F.part == "VAL"), "oc"] - 0.001; print("   by year:", g.groupby(g.index.year).agg(["count", "mean"]).round(4).to_dict("index"))
