"""EF-013-B01: baseline V1.0 across all partitions (single pre-declared look), + costs, + controls."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lib_exp import *
sig = F.rel <= -0.01
res = evaluate(sig); show("V1.0 baseline", res)
log("B01", "BASE", "V1.0", "Baseline V1.0 rel<=-1% next open->close 10bp", res, "see report")
print("\nUnconditional IWM open->close mean by partition:", {p: round(uncond("oc", p) * 100, 4) for p in PART if p != "FWD"})
print("Unconditional SPY open->close:", {p: round(uncond("oc_b", p) * 100, 4) for p in PART if p != "FWD"})
allp = sig & F.part.isin(["DEV", "VAL", "HOLD"])
g = F.loc[allp, "oc"]
print(f"\n2000-2024 pooled: n {len(g)}, gross {g.mean()*100:+.3f}%, net {(g-0.001).mean()*100:+.3f}%, t {metrics(g-0.001)['t']:.2f}")
for c in (0.0001, 0.0005, 0.001, 0.002, 0.003, 0.005):
    print(f"  cost {c*1e4:4.0f}bp RT: net {(g-c).mean()*100:+.3f}%  win {(g-c>0).mean():.0%}")
yr = (g - 0.001).groupby(g.index.year).agg(["count", "mean", "sum"]); yr["mean"] *= 100; yr["sum"] *= 100
print(yr.round(3).to_string())
