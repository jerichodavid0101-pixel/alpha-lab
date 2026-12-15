# S001 holdout look (2023-01-01 .. 2026-11-29), single look, rules frozen in SURVIVORS.md

| Year | S001 net return | 3-month T-bill avg yield |
|---|---|---|
| 2023 | +3.9% | 5.1% |
| 2024 | +6.2% | 5.0% |
| 2025 | +2.3% | 4.1% |
| 2026 (to Nov) | +1.1% | 3.8% |
| **CAGR** | **3.5%** | ~4.6% |

Ann vol 0.27%, max DD -0.3%, worst day -0.06%. Raw: results/E005_holdout.json.

**Verdict: the carry still pays, reliably, but it no longer beats cash.** Net of costs it earned less than
T-bills in 3 of 4 years and about 1 point a year less overall, before counting venue default, depeg and
margin risks. Funding has compressed since 2023, consistent with arbitrage capital (basis-trade funds,
delta-neutral stablecoins) competing it away. Not a paper-trading candidate as a standalone inefficiency.
Possible use only if the spot/collateral leg can also earn the risk-free rate (e.g. yield-bearing collateral
on a permitted venue), which would turn it into roughly T-bill + 3% with venue risk. That is a new
hypothesis (H033), not part of S001.
