"""EF-013-X01: practical economics for CAD 10k/25k/50k/100k (estimates, stated assumptions)."""
import sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from lib_exp import *
USDCAD = 1.38   # assumption (late 2026 order of magnitude); FX converted once, not per trade
IWM_PX = 255.0  # ~Dec 2026 price
SPREAD_USD = 0.01; AUCTION_SLIP_BP = 1.0  # half-spread paid each side via marketable orders; ~1bp auction slippage per side (estimate)
def rt_cost_bp(cad, broker):
    usd = cad / USDCAD; sh = int(usd // IWM_PX); notional = sh * IWM_PX
    if broker == "IBKR fixed": comm = max(1.0, 0.005 * sh) * 2
    elif broker == "zero-commission (US$)": comm = 0.0
    else: comm = 9.99 * 2
    spread = SPREAD_USD * sh  # half spread each side x2
    return sh, notional, (comm + spread) / notional * 1e4 + 2 * AUCTION_SLIP_BP
base = F.rel <= -0.01; g_all = F.loc[base & (F.index < "2025-01-01"), "oc"]; g_exp = F.loc[base & (F.part == "EXPOSED"), "oc"]
c1 = (F.rel <= -0.01) & (F.ret_b <= -0.01); g_c1 = F.loc[c1 & (F.index < "2025-01-01"), "oc"]
TPY = {"V1.0": 16.9, "C1": 5.7}
rows = ["| Capital (CAD) | Broker | Shares | RT cost (bp) | V1.0 2000-24 gross → CAD/yr | V1.0 2025-26 gross → CAD/yr | C1 2000-24 → CAD/yr |", "|---|---|---|---|---|---|---|"]
for cad in (10_000, 25_000, 50_000, 100_000):
    for b in ("IBKR fixed", "zero-commission (US$)", "C$9.99/trade"):
        sh, notl, bp = rt_cost_bp(cad, b)
        f = lambda g, tpy: (g.mean() - bp / 1e4) * notl * USDCAD * tpy
        rows.append(f"| {cad:,} | {b} | {sh} | {bp:.1f} | {f(g_all, 16.9):+,.0f} | {f(g_exp, 18.0):+,.0f} | {f(g_c1, 5.7):+,.0f} |")
txt = "\n".join(rows)
txt += f"\n\nGross means used: V1.0 2000-2024 {g_all.mean()*100:+.3f}%/trade (n {len(g_all)}), V1.0 2025-26 {g_exp.mean()*100:+.3f}% (n {len(g_exp)}), C1 2000-2024 {g_c1.mean()*100:+.3f}% (n {len(g_c1)})."
txt += "\nAssumptions (estimates, not measured): USDCAD 1.38; IWM ~US$255; 1-cent spread; 1 bp auction slippage per side; FX converted once (Norbert's gambit or USD account), so per-trade FX cost excluded. A bank FX conversion each trade (~1-2% round trip) would wipe out every variant."
txt += "\nAccount: TFSA/RRSP/cash accounts are fine for a long-only day trade; frequent day trading inside a TFSA risks the CRA treating gains as business income. Margin/short needed only for pair variants (not recommended: they lose)."
print(txt); open(ROOT / "results" / "X01_capital.md", "w").write("# X01 Capital economics (estimates)\n\n" + txt + "\n")
