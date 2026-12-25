# E055: Asset growth anomaly   (hypothesis H060)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
Fast-growing firms (by total assets) tend to over-invest, and investors extrapolate their growth; their
subsequent returns are low. Slow or shrinking asset growth firms do better (Cooper, Gulen and Schill 2008).

## Data
SEC XBRL frames us-gaap:Assets, instant frames CY2010Q1I..CY2022Q3I. Point-in-time rule: a frame is usable 4 months
after its quarter end (10-K filers can take 90 days). Limitation: the frames API serves the latest filed value,
so restated figures leak in (usually small for total assets). CIK -> ticker mapping and price panel exactly as
E054. Holdout 2023+ excluded.

## Signal and portfolio (E054 machinery)
g = log(Assets latest usable frame / Assets 4 quarters earlier); |g| > log(5) dropped as errors.
Eligible: price >= $5, dollar-volume decile >= 2. Excess return vs dollar-volume decile mean. Monthly
rebalance, equal weight, 30 bp per side on turnover per leg.
- V1 (primary): long lowest-g decile, short highest-g decile.
- V2: long-only lowest decile.
- V3: short-only highest decile.
- V4: V1 within the top-500 dollar-volume names.
n_variants = 4. NW t (3 lags). Months 2011-05 .. 2022-11.

## Rejection criteria (any one rejects H060)
1. V1 net NW t < 2.0.
2. V1 net mean <= 0 in 2017-2022.
3. V1 break-even cost < 30 bp per side.
4. Fewer than 30 names per leg on average.
