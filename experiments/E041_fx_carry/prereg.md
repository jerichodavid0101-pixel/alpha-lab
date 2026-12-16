# E041: FX carry via currency ETFs   (hypothesis H043)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
Forward premium puzzle: high-interest-rate currencies do not depreciate enough to offset their rate advantage,
so going long high-rate and short low-rate currencies earns a premium (compensation for crash risk in
risk-off episodes).

## Data
Yahoo adjusted closes for CurrencyShares ETFs FXA (AUD), FXB (GBP), FXC (CAD), FXE (EUR), FXF (CHF), FXY (JPY);
inception 2005-12..2007-02 (checked). ETF prices accrue the foreign deposit rate (minus a 0.40% fee), so ETF
returns already contain carry. FRED OECD 3-month interbank rates IR3TIB01{AU,GB,CA,EZ,CH,JP}M156N, monthly.
Sample 2007-03..2022-12.

## Rules
Month-end t: use each currency's 3-month rate for the month two months earlier (publication lag safety). Rank.
- V1 (primary): long the 2 highest-rate ETFs, short the 2 lowest, equal weight, dollar-neutral, hold one month.
- V2: 3 vs 3.  V3: long the top 2 only, in excess of T-bills (USD investor).  V4: rank weights across all 6.
Costs 5 bp per unit turnover. n_variants = 4.

## Rejection criteria (any one rejects H043, all on V1)
1. Net mean NW t < 2.0 (lags 3).
2. 2013-2022 net mean <= 0.
3. Net Sharpe < 0.4.
4. Alpha vs SPY excess return t < 1.5 (carry must not be just equity beta).
