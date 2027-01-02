# E063: Weekly reversal in large-cap stocks   (hypothesis H067)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
Market makers and other liquidity providers absorb one-sided order flow and are paid by a partial price reversal
over the next week (Lehmann 1990; Nagel 2012). Among the most liquid stocks, trading costs are lowest, so any
weekly reversal premium is most likely to survive costs there. E008 rejected the monthly version.

## Data
Cached EODHD daily adjusted closes (delisted included) for ~3,200 tickers. Universe each week: point-in-time top
500 by dollar volume at the previous month-end (EODHD monthly panel), price >= $5. Coverage of that top 500 by
the cached tickers is reported; weeks 2006-01 .. 2022-12. Holdout excluded.

## Strategy and variants (n_variants = 4)
Signal = return from Friday close t-1 week to Friday close t. Long the bottom decile (losers), short the top decile
(winners), equal weight, hold to next Friday close. Returns in excess of the equal-weight universe. Cost 5 bp per
side on turnover per leg (large caps; no borrow cost for large caps).
- V1 (primary): as above.
- V2: cost 10 bp per side.
- V3: skip a day: enter at Monday close, exit next Friday (removes bid-ask bounce and stale-price effects).
- V4: quintiles.
NW t (4 lags).

## Rejection criteria (any one rejects H067)
1. V1 net mean NW t < 2.0.
2. V1 net mean <= 0 in 2013-2022.
3. V3 net NW t < 1.5.
4. Cached-ticker coverage of the top 500 below 80% on average.
