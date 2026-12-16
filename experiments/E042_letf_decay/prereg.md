# E042: Leveraged-ETF volatility decay pair   (hypothesis H050)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
Daily-reset 2x bull and 2x bear ETFs both lose to volatility drag over multi-day horizons (compounding of
daily-levered returns), and they also pay fees and swap spreads. Shorting both, equal notional, is roughly
market-neutral and collects that decay. The cost is the borrow fee and crash-path risk (a trending market can
make one leg explode).

## Data
Yahoo adjusted closes: SSO / SDS (ProShares 2x / -2x S&P 500, 2006-07+), QLD / QID (2x / -2x Nasdaq-100),
to 2022-12. First dates are checked in the results. FRED DTB3.

## Rules
Short 0.5 NAV in each leg, rebalanced to equal notional at each month-end close. Excess return per month =
-(0.5 r_bull + 0.5 r_bear) + short-rebate at T-bill - borrow fee - 5 bp per unit turnover. (Collateral cash
earns T-bills, so the T-bill rebate is the excess over cash.)
- V1 (primary): SSO/SDS, borrow fee 3%/yr.  V2: SSO/SDS, borrow fee 6%/yr.  V3: QLD/QID, 3%/yr.
- V4: SSO/SDS, weekly rebalance, 3%/yr.
n_variants = 4.

## Rejection criteria (any one rejects H050)
1. V1 net mean NW t < 2.0 (lags 3).
2. V1 2013-2022 net mean <= 0.
3. V1 net Sharpe < 0.5.
4. V2 net mean <= 0 (must survive a realistic hard-to-borrow fee).
