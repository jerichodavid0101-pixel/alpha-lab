# E036: Option-expiration week effect   (hypothesis H019)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
Monthly equity options expire on the third Friday. Dealers who are net long options delta-hedge in a way that
pins and supports prices into expiration, and the unwinding of hedges afterwards removes that support (literature:
higher large-cap returns in expiration weeks, weaker the week after). Prediction: SPY earns more per day in the
expiration week (Mon-Fri of the week containing the third Friday) than on other days.

## Data
Yahoo adjusted closes: SPY (1993-2022), QQQ (1999-2022), IWM (2000-2022). FRED DTB3.

## Rules
Expiration week = trading days in the Mon-Fri week that contains the third Friday of the month (if that Friday
is a holiday, the week is unchanged). Daily close-to-close returns.
- V1 (primary): SPY, expiration-week vs other days, OLS on a dummy, HAC 5 lags. Strategy: hold SPY during
  expiration weeks only (enter at the prior Friday close, exit at the expiration-week Friday close), T-bills
  otherwise, 2 bp per unit turnover (4 bp per week traded); measure in excess of T-bills.
- V2: QQQ, same.  V3: SPY, the week after expiration week vs other days (expected lower).  V4: IWM, same as V1.
n_variants = 4.

## Rejection criteria (any one rejects H019)
1. V1 diff NW t < 2.0.
2. V1 2013-2022 diff <= 0.
3. V2 diff <= 0.
4. V1 strategy net excess mean per traded week NW t < 2.0 (lags 2).
