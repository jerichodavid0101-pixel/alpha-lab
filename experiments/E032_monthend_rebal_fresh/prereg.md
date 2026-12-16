# E032: Month-end stock/bond rebalancing reversal on fresh markets   (hypothesis H031)
Registered before any results were computed (see git commit time).
Origin: E001 V2 (post-hoc; SPY/TLT t 1.60, VFINX/VUSTX t 2.30). Must be tested on markets/instruments not used
in E001.

## Hypothesis and mechanism
Balanced funds and pensions rebalance to fixed stock/bond weights at month end, selling the month-to-date (MTD)
winner over the last days. The reversal is visible over L-2..L and is masked on day 1 of the new month by
turn-of-month equity inflows, so the window ends at the month-end close.

## Data (Yahoo adjusted closes, discovery to 2022-12)
- P1 (primary) Canada: XIU.TO (TSX 60) vs XBB.TO (Canadian universe bonds), 2001-2022. (Yahoo history for
  XIU.TO starts 1999-10 although the fund is older.)
- P2 UK: ISF.L (FTSE 100) vs IGLT.L (gilts), 2009-2022.
- P3 International: EFA vs BWX (international Treasuries), 2007-2022.
- P4 US, new instruments: VTI vs BND, 2007-2022 (same market as E001, different funds; least independent).

## Rules (frozen from E001 V2)
Calendar = dates where both legs trade. L = last such day of the month. At the close of L-3: D = MTD(equity) -
MTD(bond) from the prior month-end close. Position: -sign(D) on equity, +sign(D) on bonds, equal notional,
hold the closes L-2, L-1, L, flat otherwise. Costs: 4 units of turnover per event; 2 bp per unit for US-listed
pairs (P3, P4), 5 bp for TSX/LSE pairs (P1, P2).  n_variants = 4 (one per pair).

## Rejection criteria (any one rejects H031)
1. P1 net mean per event <= 0 or NW t < 2.0 (lags 2).
2. P1 2013-2022 net mean <= 0.
3. Fewer than 3 of 4 pairs with positive net mean.
4. Pooled monthly series (mean across available pairs each month) NW t < 2.0.
