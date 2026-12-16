# E034: Mid-month Treasury coupon reinvestment demand   (hypothesis H034)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
Treasury notes and bonds pay coupons and principal on the 15th and at month end. Index funds and other holders
reinvest the cash, creating buying pressure on those dates. E006/E007 already covered month end (S002, failed
holdout), so this tests the 15th, which E006 did not touch. Feb/May/Aug/Nov 15th carries the large refunding
coupons and maturities, so the effect should be stronger then.

## Data
Yahoo adjusted closes: TLT (2002-07..2022), IEF, VUSTX (1987..2002-06, out of time), ZN=F (2001..2022).

## Rules
W = {last trading day on or before the 15th, next trading day}. Other days = all days not in W and not in the
month-end window L-2..L+1. Diff test: OLS of daily return on a W dummy over the W + other-days sample, HAC 5 lags.
- V1 (primary): TLT.   V2: TLT, W in Feb/May/Aug/Nov vs W in other months (Welch t).
- V3: VUSTX 1987-2002.   V4: ZN=F.
Strategy view for V1: long TLT on W days only, 2 bp per unit turnover (4 bp per event).
n_variants = 4.

## Rejection criteria (any one rejects H034)
1. V1 diff NW t < 2.0.
2. V1 2013-2022 diff <= 0.
3. V3 diff <= 0.
4. V2 refunding-month W mean <= other-month W mean.
