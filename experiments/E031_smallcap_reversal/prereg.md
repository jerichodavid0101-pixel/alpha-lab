# E031: One-month reversal vs momentum in less-liquid small caps   (hypothesis H029, restated)
Registered before any results were computed (see git commit time).
Restatement: H029 named "small-cap ETFs"; ETFs are too few for a cross-section, so the test uses the stocks
those ETFs hold. E008 rejected 1-month reversal in the 1,000 most liquid stocks (wrong sign).

## Hypothesis and mechanism
Liquidity providers in thinly traded stocks demand a premium for absorbing order-flow imbalances, so last
month's losers among less-liquid stocks rebound next month (short-term reversal). In liquid names this is
arbitraged away; it may survive where trading is costly. Question: does it survive realistic costs?

## Data
EODHD survivorship-free monthly panel (delisted included), 2000-2022. Universe each month: stocks ranked
1,001-3,000 by dollar volume, price >= $5.

## Rules
Month-end t: sort universe on month-t return into deciles. Long bottom decile, short top decile, equal weight,
hold month t+1. Costs per side per unit turnover (names replaced, both legs).
- V1 (primary): reversal, 30 bp per side.  V2: reversal, 50 bp per side.  V3: 12-1 momentum, 30 bp.
- V4: reversal, long leg only minus universe (no shorting of illiquid names), 30 bp on the long leg.
n_variants = 4.

## Rejection criteria (any one rejects H029, all on V1 unless stated)
1. Net mean NW t < 2.0 (lags 3).
2. 2013-2022 net mean <= 0.
3. Net Sharpe < 0.4.
4. V4 net mean <= 0 (must work without shorting illiquid names).
Data check: report the first month and median universe size.
