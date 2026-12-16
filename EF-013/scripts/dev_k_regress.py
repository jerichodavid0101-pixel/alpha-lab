"""EF-013-K07..K09 (DEV only): does relative weakness carry information beyond the market's own move?
OLS with HAC SE on all DEV days: next IWM o->c ~ SPY ret_t + rel_t (+ tail dummies)."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lib_exp import *
import statsmodels.api as sm
d = F[F.part == "DEV"].dropna(subset=["oc", "ret_b", "rel", "oc_b"]).copy()
d["rel_tail"] = (d.rel <= -0.01).astype(float); d["spy_tail"] = (d.ret_b <= -0.01).astype(float)
for yv, xs in [("oc", ["ret_b", "rel"]), ("oc", ["spy_tail", "rel_tail"]), ("oc", ["ret_b", "rel", "rel_tail"]),
               ("pair_oc", ["ret_b", "rel"]), ("pair_oc", ["rel_tail", "spy_tail"]), ("oc_b", ["ret_b", "rel_tail"])]:
    if yv == "pair_oc": d["pair_oc"] = d.oc - d.oc_b
    m = sm.OLS(d[yv] * 100, sm.add_constant(d[xs])).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
    print(f"{yv:8s} ~ {'+'.join(xs):22s}", "  ".join(f"{k} {m.params[k]:+.3f} (t {m.tvalues[k]:+.2f})" for k in xs), f" R2 {m.rsquared:.4f}")
# conditional on SPY down >=1%: with vs without rel weakness
sd = d[d.ret_b <= -0.01]
a, b = sd[sd.rel <= -0.01].oc, sd[sd.rel > -0.01].oc
print(f"\nSPY<=-1% days: with rel<=-1%: n {len(a)} mean {a.mean()*100:+.3f}%  | without: n {len(b)} mean {b.mean()*100:+.3f}%  | diff t {(a.mean()-b.mean())/np.sqrt(a.var()/len(a)+b.var()/len(b)):.2f}")
