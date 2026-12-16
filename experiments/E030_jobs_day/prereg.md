# E030: Equity premium on jobs-report days   (hypothesis H028)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
Investors demand compensation for bearing macro announcement risk, so a large share of the equity premium is
earned on scheduled macro release days (Savor-Wilson). The jobs report (BLS Employment Situation) is the
biggest monthly release. Prediction: SPY earns more on jobs-report days than on other days.

## Data
Yahoo SPY (1994-2022), TLT (2002-07+), IWM (2000+). Release dates: no calendar host is reachable (FRED's
release calendar page is script-rendered; BLS and ALFRED are not allowlisted). Dates are derived from the BLS
rule: the third Friday after the week (Sun-Sat) containing the 12th of the reference month. If that Friday
is not a trading day, use the prior trading day. Known exceptions (e.g. the 2013 shutdown) are not corrected;
they add noise, not bias.

## Rules
Day D = derived release day; return = close(D-1) to close(D), i.e. hold from the prior close.
- V1 (primary): SPY, release-day vs other-day daily return; strategy long SPY on D only, cash otherwise
  (excess of T-bill not needed: one day), cost 2 bp per unit turnover (4 bp per event).
- V2: TLT, same test (risk premium should also show in bonds, sign may differ).
- V3: SPY on the day before D (placebo; should be no effect).
- V4: IWM, same as V1.
n_variants = 4.

## Rejection criteria (any one rejects H028)
1. V1 release-minus-other difference NW t < 2.0 (OLS on a dummy, HAC 5 lags).
2. V1 2013-2022 difference <= 0.
3. V1 strategy net mean per event <= 0 or NW t < 2.0.
4. V4 difference <= 0.
