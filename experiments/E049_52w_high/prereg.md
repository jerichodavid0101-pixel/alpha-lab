# E049: 52-week-high proximity   (hypothesis H057)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
Anchoring (George and Hwang 2004): investors hesitate to bid a stock through its 52-week high, so good news is
priced slowly for stocks near the high and bad news slowly for stocks far below it. Stocks near their 52-week
high should beat stocks far from it, and the effect should be distinct from 12-month momentum.

## Data
EODHD survivorship-free US monthly panel 2000-2022 (data/panels/us_monthly.parquet); holdout excluded.
Proxy: 52-week high = max of the last 12 month-end adjusted closes (including the current one). Month-end closes
understate the true intraperiod high; this is a stated limitation.

## Construction (E009 machinery)
Each month-end t: eligible = price >= $5, 12 months of history, next-month return available, dollar-volume
decile >= 2. Signal = price / 52w-high. Excess return = stock minus equal-weight mean of its dollar-volume decile.
Cost 30 bp per side on turnover (each leg).
- V1 (primary): long top decile, short bottom decile of the signal, equal weight, hold 1 month.
- V2: long-only top decile, excess return net of costs.
- V3: momentum-neutral: within each tercile of 12-1 month return, long top / short bottom signal decile; average
  the three spreads.
- V4: V1 with 6-month overlapping holdings (1/6 rebalanced each month).
n_variants = 4. NW t with 3 lags.

## Rejection criteria (any one rejects H057)
1. V1 net mean NW t < 2.0.
2. V1 net mean <= 0 over 2013-2022.
3. V3 momentum-neutral net NW t < 1.5 (the effect is just momentum).
4. V1 break-even cost < 30 bp per side.
