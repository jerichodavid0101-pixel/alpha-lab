# E008: One-month cross-sectional reversal in liquid US stocks   (hypothesis H035, stock-level H018)
Registered: 2026-12-15T06:30Z, before any results were computed.

## Hypothesis and mechanism
Liquidity providers absorb order-flow imbalances and demand compensation; stocks with the largest recent
losses (forced/impatient selling) rebound next month and recent winners give back. Cross-sectional design
gives ~100 independent stock bets per month per leg, so a holdout test has real power.
Why now: E001-E007 showed single-asset timing results fade; this tests a broad cross-sectional effect.

## Data
EODHD month-end bulk snapshots 2000-01 .. 2022-12 (lab/panel.py), US common stocks on NYSE/NASDAQ/AMEX
including delisted symbols. Returns from adjusted_close between consecutive month-ends.
Known biases: delisting-month returns are missing (stock drops out); ticker codes can be reused; liquidity
is measured from the month-end day only.

## Universe (each month-end t, using data at t only)
Close >= $5; month-end-day dollar volume rank top 1000 (V2: top 500). Requires a return over (t-1, t].

## Rules
Signal: return over (t-1, t]. Long the bottom decile, short the top decile, equal weight, held (t, t+1].
Monthly rebalance. Returns with |ret| > 200% are treated as data errors and dropped.

## Variants (n_variants = 4)
- V1 (primary): top 1000, deciles.  V2: top 500, deciles.  V3: top 1000, quintiles.
- V4: 12-1 momentum (signal = return t-12..t-1, long top decile, short bottom), top 1000; a benchmark anomaly.

## Costs
Per side 10 bps for top-1000 stocks (spread + impact), 7 bps for top-500; stress 20 bps. Cost charged on
actual turnover of each leg. Short borrow cost ignored for top-1000 names (general collateral) but noted.

## Primary metric
Mean monthly net long-short return, NW t (3 lags), annualised Sharpe, max drawdown, break-even cost.

## Rejection criteria (any one rejects H035)
1. V1 net mean NW t < 2.0.
2. 2013-2022 V1 net mean <= 0 or t < 1.0.
3. V1 break-even cost < 20 bps per side.
4. V1 net Sharpe < 0.4.
Informative: excluding January; long and short legs separately vs equal-weight universe.

## Planned robustness follow-up if it passes
Industry-neutral version (needs sector data), daily-data implementation timing (trade at t+1 close),
short-borrow cost stress, then holdout.
