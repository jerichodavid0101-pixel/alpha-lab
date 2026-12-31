# E061: Crypto cross-sectional momentum, weekly   (hypothesis H066)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
Attention and flows chase recent winners in crypto; coins with the strongest recent returns keep outperforming
the rest for a few weeks.

## Data
Binance spot USDT pairs, daily klines from data.binance.vision (delisted pairs kept), 347 symbols whose history
overlaps 2018-01..2022-09, excluding stablecoins, fiat pairs and leveraged tokens. Holdout 2023+ not downloaded.

## Universe (point-in-time)
Each Sunday 00:00 UTC (weekly close = Saturday's daily close): coins with >= 8 weeks of history and the 50 largest
by average daily USDT quote volume over the previous 28 days, with that average >= $5M.

## Strategy and variants (n_variants = 4)
Signal = return over the previous 4 weeks. Long the top quintile, short the bottom quintile, equal weight, hold
one week. Returns in excess of the equal-weight universe. Cost 10 bp per side on turnover, plus a short-side
financing cost of 15%/yr (0.29%/week, typical perp funding / borrow for liquid coins).
- V1 (primary): 4-week lookback.
- V2: 1-week lookback.
- V3: 12-week lookback.
- V4: long-only top quintile minus the equal-weight universe (no short cost).
NW t (4 lags), weeks 2018-03 .. 2022-12.

## Rejection criteria (any one rejects H066)
1. V1 net mean NW t < 2.0.
2. V1 net mean <= 0 in 2021-2022.
3. V1 net Sharpe < 0.3 (annualised, weekly x sqrt 52).
4. Fewer than 5 names per leg on average.
