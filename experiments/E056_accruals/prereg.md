# E056: Accruals anomaly   (hypothesis H061)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
Earnings made of accruals (net income above operating cash flow) are less persistent than cash earnings, and
investors over-weight them (Sloan 1996). Low-accrual firms should beat high-accrual firms.

## Data
SEC XBRL annual frames CY2009..CY2021: us-gaap:NetIncomeLoss and us-gaap:NetCashProvidedByUsedInOperatingActivities
(duration frames, each with its own fiscal-year end date), scaled by us-gaap:Assets from the instant frame of the
quarter containing the fiscal-year end (cached from E055). A fiscal year is usable 4 months after its own end
date and for at most 14 months after that (stale guard). FY2022 is excluded (usable only in 2023, holdout).
Limitation: frames serve the latest filed (possibly restated) values. Ticker mapping and prices as E054/E055.

## Signal and portfolio (E055 machinery)
accruals = (NetIncomeLoss - CFO) / Assets; |accruals| > 1 dropped as errors.
Eligible: price >= $5, dollar-volume decile >= 2. Excess vs dollar-volume decile mean, monthly rebalance, equal
weight, 30 bp per side on turnover per leg.
- V1 (primary): long lowest-accrual decile, short highest-accrual decile.
- V2: long-only lowest decile.
- V3: short-only highest decile.
- V4: V1 within the top-500 dollar-volume names.
n_variants = 4. NW t (3 lags). Months 2010-05 .. 2022-11.

## Rejection criteria (any one rejects H061)
1. V1 net NW t < 2.0.
2. V1 net mean <= 0 in 2017-2022.
3. V1 break-even cost < 30 bp per side.
4. Fewer than 30 names per leg on average.
