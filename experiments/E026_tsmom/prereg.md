# E026: Cross-asset time-series momentum with vol targeting   (hypothesis H006)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
Investors under-react to slow-moving news and then chase trends; hedgers pay trend followers. Assets with
positive past-year excess returns keep rising next month, negative ones keep falling (Moskowitz-Ooi-Pedersen).
Known and widely traded since ~2010, so the question is whether it still pays net of costs in ETFs.

## Data
Yahoo adjusted closes: SPY EFA EEM TLT IEF GLD DBC UUP (each from its inception; enters once it has 13 months
of history), 2002-07..2022-12. FRED DTB3 for cash.

## Rules
Month-end a: for each asset, signal = sign of the past-12-month return in excess of cash. Weight
w_i = signal x (10% / 60-day realised annual vol) / N_available. Gross exposure capped at 3. Hold one month.
Returns in excess of DTB3 (positions financed at the bill rate). Costs 3 bp per unit turnover.
## Variants (n_variants = 4)
- V1 (primary): 12m lookback.  V2: 6m.  V3: 3m.  V4: 12m, equal weight (sign / N), no vol scaling.

## Rejection criteria (any one rejects H006, all on V1)
1. Net mean NW t < 2.0 (lags 3).
2. 2013-2022 mean <= 0.
3. Net Sharpe < 0.4.
4. Alpha vs SPY and TLT excess returns (spanning regression) NW t < 1.5.
