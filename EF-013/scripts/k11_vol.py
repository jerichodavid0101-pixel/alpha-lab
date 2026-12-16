"""EF-013-K11: does relative weakness predict next-day IWM volatility beyond VIX, own vol and market move? (HAC OLS per partition)"""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lib_exp import *
import statsmodels.api as sm
F["abs_b"] = F.ret_b.abs(); F["abs_a"] = F.ret_a.abs(); F["tail"] = (F.rel <= -0.01).astype(float); F["vixd"] = F.vix / 100
F["pos_tail"] = (F.rel >= 0.01).astype(float)
out = []
for p in ["DEV", "VAL", "HOLD", "EXPOSED"]:
    d = F[F.part == p].dropna(subset=["next_absret", "abs_b", "abs_a", "vixd", "a_vol20", "tail"])
    m = sm.OLS(d.next_absret * 100, sm.add_constant(d[["abs_a", "abs_b", "vixd", "a_vol20", "tail", "pos_tail"]])).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
    s = f"{p}: rel<=-1% dummy {m.params['tail']:+.3f} pp (t {m.tvalues['tail']:+.2f}); rel>=+1% dummy {m.params['pos_tail']:+.3f} (t {m.tvalues['pos_tail']:+.2f}); n {len(d)}"
    print(s); out.append(s)
open(ROOT / "results" / "K11_volatility.md", "w").write("# K11 next-day |IWM return| ~ |IWM_t| + |SPY_t| + VIX + 20d vol + tail dummies (HAC)\n" + "\n".join(out) + "\n")
