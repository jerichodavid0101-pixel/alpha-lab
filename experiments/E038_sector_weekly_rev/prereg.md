# E038: Sector ETF short-term (weekly) reversal   (hypothesis H018)
Registered before any results were computed (see git commit time).
Context: E022's placebo arm showed QTD-winner sectors lagging over the last 5 days of every month (-35 bp, t -2.0),
i.e. a hint of short-horizon sector reversal. This test is pre-registered on a different horizon (weekly) and rule.

## Hypothesis and mechanism
Flow-driven sector moves (ETF creations/redemptions, sector rotation by fast money) overshoot over days and partly
reverse the next week as liquidity providers are repaid.

## Data
Yahoo adjusted closes, 9 SPDR sectors (all from 1998-12; first dates checked) and SPY, 1999-2022.
Replication: Vanguard sector ETFs (VAW VDE VFH VIS VGT VDC VPU VHT VCR, 2004+).

## Rules
Each Friday close (last trading day of the week): rank sectors on the past-week return. Long the 3 worst, short
the 3 best, equal weight, dollar-neutral, hold to the next Friday close. Cost 3 bp per unit turnover.
- V1 (primary): 1-week formation.  V2: 2-week formation.  V3: V1 skipping one day (enter at Monday close).
- V4: V1 on Vanguard sectors.
n_variants = 4.

## Rejection criteria (any one rejects H018)
1. V1 net weekly mean NW t < 2.0 (lags 2).
2. V1 2013-2022 net mean <= 0.
3. V1 annualised net Sharpe < 0.4.
4. V4 net mean <= 0.
