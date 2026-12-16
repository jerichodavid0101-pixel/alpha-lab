# E044: Gold miners vs gold spread mean reversion   (hypothesis H048)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
Gold miners' value is mostly a levered claim on the gold price. When GDX and GLD diverge (miner-specific flows,
equity-market moves), arbitrage-minded investors push them back together, so extreme spread deviations revert.

## Data
Yahoo adjusted closes GDX (2006-05+) and GLD (2004-11+), daily to 2022-12; first dates checked in results.

## Rules
Hedge ratio b_t = OLS slope of log GDX on log GLD over the trailing 252 days (past data only). Spread
S = log GDX - b log GLD; z = (S - mean_252) / sd_252. Positions decided at close t, earn t+1.
- V1 (primary): enter long spread (long GDX, short b x GLD, notional 1 on GDX) when z < -2, short spread when
  z > 2; exit when z crosses 0. Max holding 60 days.
- V2: entry |z| > 1.5.  V3: entry |z| > 2.5.  V4: V1 with GDX hedged against GLD and SPY (two-factor b).
Costs 3 bp per side per leg.  n_variants = 4.

## Rejection criteria (any one rejects H048, all on V1)
1. Net mean per trade <= 0 or trade-level t < 2.0.
2. 2013-2022 net mean per trade <= 0.
3. Fewer than 30 trades.
4. Annualised net Sharpe of the daily strategy return < 0.4.
