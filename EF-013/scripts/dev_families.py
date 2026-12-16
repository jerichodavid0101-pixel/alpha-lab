"""EF-013 DEV-only exploration, families A-D, F-K (daily data). Prints DEV stats only; VAL/HOLD never computed here."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lib_exp import *
D = ["DEV"]
def nonoverlap(mask, k):
    out = pd.Series(False, index=mask.index); last = -10**9; pos = {d: i for i, d in enumerate(mask.index)}
    for d in mask.index[mask.fillna(False)]:
        i = pos[d]
        if i > last + k - 1 + 0: out[d] = True; last = i
    return out
F["pair_oc"] = F.oc - F.oc_b
F["beta_oc"] = F.oc - F.beta60 * F.oc_b
F["gap_tr"] = F.gap   # overnight, raw prices
F["c_o_c1"] = F.cc1   # signal close -> next close (needs MOC entry on signal day)
for k in (3, 5, 10):
    F[f"pair_o_c{k}"] = F[f"o_c{k}"] - F[f"spy_o_c{k}"]
rows = []
def run(eid, fam, desc, mask, ret="oc", cm=1.0, k=1):
    m = mask.fillna(False)
    if k > 1: m = nonoverlap(m, k)
    r = evaluate(m, ret, parts=D, cost_mult=cm); show(f"{eid} {desc}"[:28], r); log(eid, fam, "dev", desc, r, "explore"); rows.append((eid, fam, desc, r["DEV"]))
base = F.rel <= -0.01
# Family A: magnitude
for i, th in enumerate([0.005, 0.0075, 0.01, 0.0125, 0.015, 0.02, 0.025, 0.03]):
    run(f"A{i+1:02d}", "A", f"rel<=-{th*100:.2f}%", F.rel <= -th)
for i, z in enumerate([1.5, 2.0, 2.5, 3.0]):
    run(f"A{9+i:02d}", "A", f"rel_z60<=-{z}", F.rel_z60 <= -z)
run("A13", "A", "rel in (-1.5%,-1%] band", (F.rel <= -0.01) & (F.rel > -0.015))
run("A14", "A", "rel<=-1% total-return closes", F.rel_tr <= -0.01)
# Family B: construction
run("B01d", "B", "2-day rel<=-1.5%", F.rel_r3.isna() | True & (F["rel_r3"] * 0 + (F.a_r1 - F.b_r1) + (F.a_r1.shift() - F.b_r1.shift()) <= -0.015))
run("B02", "B", "3-day rel<=-2%", F.rel_r3 <= -0.02)
run("B03", "B", "5-day rel<=-3%", F.rel_r5 <= -0.03)
run("B04", "B", "20d ratio dev<=-3%", F.ratio_dev20 <= -0.03)
run("B05", "B", "beta resid z<=-2", F.resid_z <= -2)
run("B06", "B", "beta resid<=-1%", F.resid <= -0.01)
run("B07", "B", "corr drop>0.2 & rel<=-1%", (F.corr_chg <= -0.2) & base)
run("B08", "B", "1d<=-1% & 5d rel<=-2%", base & (F.rel_r5 <= -0.02))
# Family C: market conditions (applied to baseline)
run("C01", "C", "base & SPY up day", base & (F.ret_b > 0.002))
run("C02", "C", "base & SPY flat", base & (F.ret_b.abs() <= 0.002))
run("C03", "C", "base & SPY down day", base & (F.ret_b < -0.002))
run("C04", "C", "base & SPY>200dMA", base & (F.b_ma200 > 0))
run("C05", "C", "base & SPY<200dMA", base & (F.b_ma200 <= 0))
run("C06", "C", "base & VIX<20", base & (F.vix < 20))
run("C07", "C", "base & VIX>=25", base & (F.vix >= 25))
run("C08", "C", "base & VIX up day", base & (F.vix_chg > 0))
run("C09", "C", "base & VIX down day", base & (F.vix_chg <= 0))
run("C10", "C", "base & 10y rising 5d", base & (F.y10_chg5 > 0))
run("C11", "C", "base & 10y falling 5d", base & (F.y10_chg5 <= 0))
run("C12", "C", "base & credit improving 5d", base & (F.credit_r5 > 0))
run("C13", "C", "base & credit worsening 5d", base & (F.credit_r5 <= 0))
run("C14", "C", "base & breadth weak(RSP<SPY)", base & (F.breadth_r1 < 0))
run("C15", "C", "base & IWM>200dMA", base & (F.a_ma200 > 0))
run("C16", "C", "base & IWM<200dMA", base & (F.a_ma200 <= 0))
# Family D: volume / close location
run("D01", "D", "base & IWM relvol>1.5", base & (F.a_relvol > 1.5))
run("D02", "D", "base & IWM relvol<1", base & (F.a_relvol < 1))
run("D03", "D", "base & close near low (clv<.2)", base & (F.a_clv < 0.2))
run("D04", "D", "base & close off low (clv>.5)", base & (F.a_clv > 0.5))
run("D05", "D", "base & Friday signal", base & (F.dow == 4))
run("D06", "D", "base & IWM/SPY relvol>1.3", base & (F.a_relvol / F.b_relvol > 1.3))
# Family E (daily-resolvable parts): overnight vs session
run("E01", "E", "base: overnight gap only", base, "gap")
run("E02", "E", "base: MOC entry -> next close", base, "c_o_c1")
# Family F: exits (non-overlapping)
for k in (3, 5, 10):
    run(f"F{k:02d}", "F", f"base hold open->close t+{k}", base, f"o_c{k}", k=k)
# Family G: stops on daily bars, conservative (stop assumed hit at stop price if low breaches; no gap-through benefit)
for i, sl in enumerate([0.005, 0.01, 0.015, 0.02]):
    F[f"oc_sl{sl}"] = np.where(F.mae <= -sl, -sl, F.oc)
    run(f"G{i+1:02d}", "G", f"base stop -{sl*100:.1f}%", base, f"oc_sl{sl}")
F["oc_atr"] = np.where(F.mae <= -F.atr14_pct * 0.5, -F.atr14_pct * 0.5, F.oc); run("G05", "G", "base stop 0.5 ATR", base, "oc_atr")
# Family I: market neutral
run("I01", "I", "base long IWM/short SPY o->c", base, "pair_oc", cm=2)
run("I02", "I", "base beta-neutral o->c", base, "beta_oc", cm=2)
run("I03", "I", "base pair hold 5d", base, "pair_o_c5", cm=2, k=5)
# Family J: calendar
run("J01", "J", "base & last 3 tdays of month", base & (F.tdays_to_me <= 2))
run("J02", "J", "base & first 3 tdays of month", base & (F.tday_of_m <= 2))
run("J03", "J", "base & opex week", base & F.opex_week)
run("J04", "J", "base & quarter-end window", base & F.qend)
run("J05", "J", "base & June recon window", base & F.recon_window)
run("J06", "J", "base & next day ~NFP", base & F.nfp_next)
run("J07", "J", "base & Monday signal", base & (F.dow == 0))
# Family K: alternative hypotheses
run("K01", "K", "continuation: short IWM next o->c", base, "neg_oc") if False else None
F["neg_oc"] = -F.oc; run("K01", "K", "continuation (short IWM o->c)", base, "neg_oc")
run("K02", "K", "SPY o->c after IWM rel weak", base, "oc_b")
run("K03", "K", "SPY down>=1% (no rel cond) IWM o->c", F.ret_b <= -0.01)
run("K04", "K", "IWM down>=1% (any) IWM o->c", F.ret_a <= -0.01)
run("K05", "K", "rel<=-1% & IWM itself up", base & (F.ret_a > 0))
run("K06", "K", "IWM outperf>=1% (mirror) o->c", F.rel >= 0.01)
