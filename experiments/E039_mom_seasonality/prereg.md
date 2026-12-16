# E039: Momentum seasonality timing overlay   (hypothesis H040)
Registered before any results were computed (see git commit time).
H025 (bond ETF discounts) was skipped: it needs daily ETF NAV history, which neither Yahoo nor the EODHD plan
provides (blocker logged).

## Hypothesis and mechanism
E022/E023 found past losers beat past winners in quarter-start months (Jan/Apr/Jul/Oct) and the reverse in other
months, matching published momentum seasonality (window dressing and tax-loss reversals at quarter turns). An
overlay that holds 12-1 momentum only outside quarter-start months should beat always-on momentum.
This is post-hoc on the same data, so the bar is high and the result is at most a watchlist item.

## Data and rules
EODHD survivorship-free monthly panel, top 1000 by dollar volume, price >= $5, 2000-2022 (same as E008 V4).
12-1 momentum decile long-short, equal weight, 10 bp per side.
- V1 (primary): overlay, flat in Jan/Apr/Jul/Oct, on otherwise.  Benchmark: always-on momentum.
- V2: overlay flat in January only.  V3: overlay that holds the *reverse* (reversal) in quarter-start months.
- V4: V1 with 20 bp per side.
n_variants = 4.

## Rejection criteria (any one rejects H040)
1. V1 net mean NW t < 2.0 (lags 3).
2. V1 net Sharpe minus always-on Sharpe < 0.2.
3. V1 2013-2022 net mean <= 0.
4. V4 net mean <= 0.
