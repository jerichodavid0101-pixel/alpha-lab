# E037: Pre-holiday effect   (hypothesis H021)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
Short sellers cover and investors' mood improves before market holidays (Ariel 1990; Lakonishok-Smidt 1988):
the trading day before an exchange holiday has unusually high returns. Widely published, so the question is
whether it survived after publication.

## Data
Yahoo: SPY (1993-2022), IWM (2000-2022), ^GSPC (1950-1992, out of time; price index).

## Rules
Pre-holiday day: a trading day whose next trading day is more than one weekday later (a weekday exchange
closure follows). Unscheduled closures are dropped (not knowable in advance): 1985-09-27, 1994-04-27,
2001-09-11..14, 2004-06-11, 2007-01-02, 2012-10-29..30, 2018-12-05.
- V1 (primary): SPY pre-holiday vs other days, OLS on a dummy, HAC 5 lags. Strategy: hold SPY only on
  pre-holiday days (close to close), cash otherwise, 4 bp per event.
- V2: IWM.  V3: ^GSPC 1950-1992.  V4: SPY post-holiday day (report).
n_variants = 4.

## Rejection criteria (any one rejects H021)
1. V1 diff NW t < 2.0.
2. V1 2013-2022 diff <= 0.
3. V3 diff <= 0 or t < 2.0 (the effect must exist out of time).
4. V1 strategy net mean per event NW t < 2.0 (lags 1).
