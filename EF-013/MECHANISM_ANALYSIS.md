# EF-013 mechanism analysis

**Bottom line: there is no evidence of a *relative* (small-vs-large) reversal. What exists is a market-wide
crash-day bounce, which IWM shows with its higher beta (about 1.2 to SPY).**

| Candidate mechanism | Test | Result | Grade |
|---|---|---|---|
| IWM is temporarily cheap vs SPY and converges | Long IWM / short SPY next session (I01, I02, I03; C1 pair) | Negative or zero in every partition: DEV −0.13% (t −1.86), C1 pair HOLD −0.27% (t −1.63). IWM does not outperform SPY after relative weakness | REJECTED |
| Relative weakness adds information beyond the market move | OLS of next IWM o→c on SPY return and relative return, DEV (K07 regress) | SPY return coefficient −7.7 (t −2.1); relative return −1.5 (t −0.2). The "signal" is the market move | REJECTED in general |
| Joint stress: relative weakness matters only when SPY also falls ≥1% | C1 vs SPY≤−1% days without relative weakness | Positive difference in all 4 partitions (t 2.53, 1.87, 1.18, 0.60) but small samples, fails holdout criteria | PROMISING (weak) |
| Liquidity provision premium rising with volatility (Nagel 2012) | V1.0 by VIX bucket; C1/C2 | VIX<20: negative; VIX≥30: +0.24% (t 0.87). Gains cluster in 2008-11 and 2020 | Consistent (P) |
| Placebo: any random day | 5,000 random draws | V1.0 beats random days (p 0.012), but **not** random SPY≤−1% days (p 0.37) | Explained by market down-day bounce |
| Predicts volatility rather than direction (K11) | HAC regression of next-day abs return on own/market moves, VIX, realised vol | Signal dummy adds +0.06 pp (t 0.6) DEV, +0.32 pp (t 2.3) HOLD, ~0 VAL/EXPOSED | INCONCLUSIVE (mostly vol clustering) |
| Continuation instead of reversal (K01) | Short IWM next session | DEV −0.31% (t −1.97) | REJECTED |
| Large caps overpriced, not small caps cheap (K02) | SPY next o→c after signal | DEV +0.04% (t 0.34) | REJECTED |
| A few extraordinary events explain everything | Outliers, leave-one-year-out | 2000-2026 mean +0.023% → −0.038% after removing the 3 best trades; dropping 2025 alone takes it to −0.004% | SUPPORTED: profitability is outlier-driven |
| Month-end / quarter-end rebalancing (J01, J04) | Calendar subsets | n 29 / 9, ≈0 / +0.36% (DEV) | INCONCLUSIVE (tiny n) |
| Option expiration (J03) | OpEx-week signals | DEV −0.40% (t −1.14) | REJECTED |
| Russell reconstitution (J05) | June recon window | n 5, −0.31% | INCONCLUSIVE (tiny n) |
| Macro releases (J06 NFP approx.; FOMC/CPI) | NFP next day; FOMC/CPI calendars | NFP n 15, +0.02%; FOMC/CPI BLOCKED (calendar hosts not reachable) | INCONCLUSIVE / BLOCKED |
| Credit deterioration vs temporary selling | credit_r1/credit_r5 (HYG/IEF) | Worse same-day credit was linked to better next-day returns in DEV (rho −0.20) and again 2013-26 (rho −0.15, p 0.03). Selling during credit stress rebounds; mild relative weakness on calm credit does not | P (weak, 1 of 2 OOS-confirmed features out of 42) |
| ETF creations/redemptions, dealer gamma, short interest, closing-auction imbalance | — | No free point-in-time data | BLOCKED |
| Manipulation | — | No evidence sought or found; none claimed | — |

Why small caps underperform on these days (documented + inferred): higher beta and lower liquidity mean they
fall more when the market sells off (D); funding/margin pressure hits less liquid assets first (D, Brunnermeier &
Pedersen); on calm days, 1% relative underperformance is mostly rate-sensitivity or sector news (regional banks,
biotech) that keeps going (P: kre_rel1 is the strongest DEV feature, but it failed out of sample).
