# E058: Cash-flow yield value   (hypothesis H063)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
Investors over-extrapolate growth and under-price firms that generate a lot of cash relative to their market
value. Measuring value with operating cash flow avoids accounting distortions in book value and earnings.

## Data
Operating cash flow: SEC XBRL annual frames CY2009-CY2021 (cached in E056), usable 4 months after fiscal-year end
for at most 14 months. Shares: dei cover-page shares (cached in E054), usable 3 months after the quarter end,
split-adjusted to month t with the EODHD split factor. Price: EODHD raw month-end close. FY2022 excluded.
Limitation: latest (possibly restated) values. Ticker mapping, prices, machinery as E054/E056.

## Signal and portfolio
cfy = CFO / (close_t x split-adjusted shares). |cfy| > 2 dropped as errors. Eligible: price >= $5,
dollar-volume decile >= 2. Excess vs dollar-volume decile mean, monthly rebalance, equal weight, 30 bp per side.
- V1 (primary): long highest-cfy decile, short lowest-cfy decile (lowest includes cash burners).
- V2: long-only highest decile.
- V3: V1 excluding firms with negative CFO (pure valuation spread among cash generators).
- V4: V1 within the top-500 dollar-volume names.
n_variants = 4. NW t (3 lags). Months 2010-06 .. 2022-11.

## Rejection criteria (any one rejects H063)
1. V1 net NW t < 2.0.
2. V1 net mean <= 0 in 2017-2022.
3. V1 break-even cost < 30 bp per side.
4. Fewer than 30 names per leg on average.
