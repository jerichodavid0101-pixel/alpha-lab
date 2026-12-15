# E023: Quarter-start stock reversal excluding January   (hypothesis H039)
Registered before any results were computed (see git commit time). Post-hoc origin: E022 V3 found
loser-minus-winner (past 3m) earns more in quarter-start months (diff t 2.95), January included. This test
removes January so tax-loss selling cannot drive it. Same data as E022 (no fresh sample available before the
holdout), so the bar is higher than usual.

## Data
EODHD survivorship-free monthly panel, 2000-2022, top 1000 by dollar volume, price >= $5 (same as E022 V3).

## Rules
At each month end, sort on past-3-month return. LMW = next-month return of the loser decile minus the winner
decile, equal-weight. Quarter-start months ex-January: Apr, Jul, Oct (QS3). Comparison: non-quarter-start
months (Feb, Mar, May, Jun, Aug, Sep, Nov, Dec). Strategy: hold LMW only in QS3 months, cash otherwise;
cost 10 bp per unit turnover = 4 units per traded month = 40 bp.

## Variants (n_variants = 4)
- V1 (primary): decile, past 3 months.  V2: quintile.  V3: past 1 month formation.  V4: January only (report).

## Pass criteria for candidate (all on V1)
1. QS3 minus non-QS months LMW difference > 0 with Welch t >= 2.0.
2. 2013-2022 difference > 0.
3. Strategy net mean per traded month > 0 with NW t >= 2.0 (lags 1).
