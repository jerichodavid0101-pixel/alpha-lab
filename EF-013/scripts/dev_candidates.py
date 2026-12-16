"""DEV stats for composite candidates before freezing (logged as trials)."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lib_exp import *
base = F.rel <= -0.01
C = {"K07 rel<=-1% & SPY<=-1%": base & (F.ret_b <= -0.01),
     "K08 rel<=-1% & SPY<=-1% & clv<.2": base & (F.ret_b <= -0.01) & (F.a_clv < 0.2),
     "K09 SPY<=-1% & rel_z60<=-2": (F.ret_b <= -0.01) & (F.rel_z60 <= -2),
     "K10 SPY<=-1% & VIX>=25 & rel<=-1%": base & (F.ret_b <= -0.01) & (F.vix >= 25)}
for k, m in C.items():
    r = evaluate(m, parts=["DEV"]); show(k, r); log(k.split()[0], "K", "dev", k[4:], r, "explore")
    F["pair_oc"] = F.oc - F.oc_b; r = evaluate(m, "pair_oc", parts=["DEV"], cost_mult=2); show(k + " PAIR", r); log(k.split()[0] + "p", "I", "dev", k[4:] + " pair", r, "explore")
