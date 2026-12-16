# E043: Last-30-minute move reversal overnight   (hypothesis H046)
Registered before any results were computed (see git commit time).
Note: E011 tested whether the day's move *continues* into the last 30 minutes (rejected). This tests whether
the last-30-minute move itself *reverses* overnight into the next morning.

## Hypothesis and mechanism
Market-on-close and end-of-day rebalancing flow (leveraged ETFs, index funds, pensions) pushes prices in the last
half hour without information; liquidity providers who absorb it are repaid when the flow is gone, so the move
partly reverses from the close to the next morning.

## Data
Massive 1-minute bars (cached from E011): SPY, QQQ, IWM, 2017-2022. Points: 15:29 bar close (P1530), 15:59 bar
close (PC, last regular-session minute), next day 09:59 bar close (P1000). Ex-dividend days (from Yahoo
close/adjclose ratio changes) are dropped because the overnight drop is mechanical.

## Rules
Signal s = -sign(PC / P1530 - 1). Enter at PC (approximation: the last minute's price; a live version would use
a 15:58 signal and trade in the final minute), exit at next day's P1000. Cost 1 bp per side (2 bp per trade).
- V1 (primary): SPY.  V2: QQQ.  V3: IWM.  V4: SPY, trade only when |last-30-min move| > 2x its trailing
  60-day standard deviation.
n_variants = 4.

## Rejection criteria (any one rejects H046)
1. V1 net mean per trade <= 0 or NW t < 2.0 (lags 5).
2. V1 2021-2022 net mean <= 0.
3. Fewer than 2 of V1-V3 with positive net mean.
4. V1 gross mean < 3 bp (too thin to survive real execution).
