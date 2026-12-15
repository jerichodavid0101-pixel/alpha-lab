# E015: Volatility-managed exposure across asset classes   (hypothesis H022)
Registered: 2026-12-15T12:15Z, before any results were computed.

## Hypothesis and mechanism
Volatility rises faster than expected returns in stress (leverage effect, forced deleveraging), so scaling
exposure inversely to recent volatility improves risk-adjusted returns (Moreira-Muir). Critics (Cederburg et
al. 2020) find little out-of-sample gain once compared at equal volatility. E003's benchmark showed vol
management lifting SPY Sharpe 0.53 -> 0.69 in 2006-22.

## Data
Yahoo adjusted closes, to 2022-12: SPY, EFA, IWM, TLT, GLD, HYG (each from inception; HYG 2007).

## Rules
w_t = min(1.5, sigma_LR_t / sigma_t), sigma_t = trailing realized vol (annualised), sigma_LR_t = expanding mean
of sigma up to t (past only, >= 252 days). Weight set at close t for day t+1. Cash earns 0.
Comparison: spanning regression managed = a + b * unmanaged + e (daily, HAC 10 lags), alpha annualised.
Portfolio: equal-risk combination (each asset's series scaled by its trailing 252d vol) of managed vs unmanaged.

## Variants (n_variants = 4)
- V1 (primary): sigma = 21-day realized.  V2: 63-day.  V3: EWMA lambda 0.94.  V4: 21-day downside semi-vol.

## Costs
2 bps per unit turnover.

## Rejection criteria (any one rejects H022)
1. V1: fewer than 4 of 6 assets with spanning alpha t >= 1.5.
2. V1 portfolio (managed vs unmanaged, equal-risk) alpha t < 2.0.
3. V1 portfolio alpha in 2013-2022 <= 0.
4. V1 portfolio alpha excluding 2008 and 2020 <= 0.
