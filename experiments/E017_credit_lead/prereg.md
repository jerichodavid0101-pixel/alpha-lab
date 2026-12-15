# E017: Credit spreads lead equities   (hypothesis H020)
Registered: 2026-12-15T14:15Z, before any results were computed.

## Hypothesis and mechanism
Credit investors price default risk first; equity investors under-react to credit-market news. Widening
corporate spreads should predict lower equity returns over the following week.

## Data
FRED BAA10Y (Moody's Baa minus 10y Treasury, daily 1986+), DBAA and DAAA; Yahoo SPY (1993+), HYG (2007+).
FRED daily values are published the next business day, so the signal for week w (Friday value) is first
usable at Monday's close. Discovery to 2022-12.

## Rules
Weeks run Monday close to next Monday close. Signal = change in spread from previous Friday to this Friday.
Strategy: long SPY for the week if signal <= 0 (tightening), else cash (0). Costs 2 bp per unit turnover.
## Variants (n_variants = 4)
- V1 (primary): BAA10Y 1-week change.  V2: BAA10Y 4-week change.  V3: (DBAA - DAAA) 1-week change.
- V4: daily HYG-minus-(beta*SPY) residual return on day t predicting SPY on day t+1 (2007+), long if > 0.

## Rejection criteria (any one rejects H020)
1. V1 predictive regression slope of next-week SPY return on signal: NW t > -2.0 (needs to be <= -2).
2. V1 strategy net Sharpe < buy-and-hold Sharpe + 0.15 (same weeks).
3. 2013-2022 slope t > -1.0.
4. Excluding 2008 and 2020, slope >= 0.
