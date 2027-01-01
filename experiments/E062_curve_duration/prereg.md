# E062: Yield-curve slope duration timing   (hypothesis H069)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
A steep yield curve signals a high term premium (Campbell-Shiller 1991; Fama-Bliss 1987), so long Treasury bonds
should earn more over T-bills when the 10y-2y slope is high. Timing duration on the slope could beat buy-and-hold.

## Data
FRED T10Y2Y (daily, market data, not revised), DTB3 (T-bill rate). Bond returns: Yahoo VUSTX (Vanguard long-term
Treasury fund, total-return adjusted close, from 1986) and VFITX (intermediate Treasury fund); TLT from 2002.
Month-end values; signal known at the close of month t, return earned in month t+1. Holdout 2023+ excluded.
Series first dates are printed and checked.

## Tests and variants (n_variants = 4)
Excess return = monthly bond return minus DTB3/12 (DTB3 of month t).
- V1 (primary): predictive regression of next-month VUSTX excess return on the month-end slope, 1987-02..2022-12,
  NW t (6 lags).
- V2: timing strategy: hold VUSTX when the slope is above its expanding median (from 1977 onward data), else
  T-bills; 5 bp per switch. Compare net Sharpe with buy-and-hold VUSTX.
- V3: V1 with VFITX.
- V4: V1 with TLT, 2002-08..2022-12.

## Rejection criteria (any one rejects H069)
1. V1 slope coefficient NW t < 2.0.
2. V1 coefficient <= 0 in 2006-2022.
3. V2 timed net Sharpe minus buy-and-hold Sharpe < 0.10.
4. V4 coefficient <= 0.
