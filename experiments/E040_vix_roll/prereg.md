# E040: VIX futures roll yield with term-structure timing   (hypothesis H042)
Registered before any results were computed (see git commit time). New hypothesis batch H042-H050 registered
this shift (HYPOTHESES.csv).

## Hypothesis and mechanism
Buyers of volatility insurance overpay: VIX futures usually trade above expected future VIX (contango) and roll
down toward spot, so a short position in a constant-maturity VIX futures fund earns a premium. The premium is
paid back in crashes. Timing: stay short only when spot VIX is below 3-month VIX (contango), which is when roll
yield is positive and crash risk is lower. E003 used the same ratio to time SPY (rejected); here the asset is the
VIX futures fund itself.

## Data
Yahoo VIXY (1-month constant-maturity VIX futures ETF), 2011-01..2022-12 (inception checked: 2011-01-04).
FRED VIXCLS and VXVCLS (3-month VIX) closes. FRED DTB3.

## Rules
Position decided at close t using that day's VIX/VIX3M; return is VIXY's next-day return. Short position -1 x
NAV, rebalanced daily (daily short return = -r). Costs: 5 bp per unit turnover plus a 3%/yr borrow fee while
short. Cash earns T-bills (reported as excess over T-bills).
- V1 (primary): short when VIX/VIX3M < 1.0, flat otherwise.
- V2: always short.  V3: short when ratio < 0.9.  V4: V1 at half size (0.5x).
n_variants = 4.

## Rejection criteria (any one rejects H042, all on V1)
1. Net excess mean NW t < 2.0 (lags 5).
2. 2013-2022 net mean <= 0.
3. Net Sharpe < 0.5.
4. Max drawdown worse than -60% (not survivable as specified).
Also report alpha vs SPY and the worst day.
