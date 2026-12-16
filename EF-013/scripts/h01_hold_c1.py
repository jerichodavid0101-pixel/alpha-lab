"""EF-013-H01: single HOLD (2019-2024) look for C1 under amendment A1. Logged to validated/HOLDOUT_LOG.md."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from criteria import *
from datetime import datetime, timezone
LOG = ROOT / "validated" / "HOLDOUT_LOG.md"
if LOG.exists() and "EF013-V2.0-C1" in LOG.read_text(): raise SystemExit("C1 already had its HOLD look")
LOG.open("a").write(f"| {datetime.now(timezone.utc).isoformat(timespec='seconds')} | EF013-V2.0-C1 | amendment A1 | HOLD 2019-2024 |\n")
m = (F.rel <= -0.01) & (F.ret_b <= -0.01)
r, c = check(m, "HOLD", pooled_parts=["DEV", "VAL", "HOLD"]); c["1_n>=20(A1)"] = r["n"] >= 20; c.pop("1_n>=30", None)
show("C1 HOLD", {"HOLD": r}); print(c, "DSR", round(r.get("dsr", np.nan), 3), "trials", r.get("dsr_trials"))
log("EF013-V2.0-C1", "HOLD", "frozen-A1", "C1 HOLD look under A1", {"HOLD": r}, "PASS" if all(c.values()) else "FAIL")
g = F.loc[m & (F.part == "HOLD"), "oc"] - 0.001
print(g.groupby(g.index.year).agg(["count", "mean", "sum"]).round(4).to_string()); print(g.round(4).to_string())
F["pair_oc"] = F.oc - F.oc_b; rp = evaluate(m, "pair_oc", parts=["HOLD"], cost_mult=2); show("C1 HOLD pair", rp)
