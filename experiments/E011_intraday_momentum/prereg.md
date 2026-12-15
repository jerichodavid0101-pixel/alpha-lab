# E011: Intraday momentum into the close   (hypothesis H007)
Registered: 2026-12-15T09:20Z, before any results were computed.

## Hypothesis and mechanism
Leveraged and inverse ETFs must rebalance near the close in the direction of the day's move (buy on up
days, sell on down days), and short-gamma option dealers hedge the same way. Late informed trading also
follows the day's news. Prediction: the return from the prior close to 15:30 ET predicts the 15:30-16:00
return with the same sign. Driver (LETF AUM, 0DTE options volume) has grown, so decay is less likely.

## Data
Massive (ex-Polygon) 1-minute aggregates, regular session, SPY (primary), QQQ, IWM. Plan history starts
~2017 -> discovery 2017-01 .. 2022-12 (~1,500 days). Close proxy = close of the 15:59 bar; P1530 = close of the
15:29 bar (known at 15:30); P1000 = close of the 09:59 bar. Half days are excluded.

## Rules
r_day = P1530 / prior close - 1; r_last = close / P1530 - 1.
Position at 15:30: s = sign(r_day), held to the close (market-on-close exit). Flat overnight.

## Variants (n_variants = 4)
- V1 (primary): s = sign(r_day), every day.
- V2: s = sign(P1000 / prior close - 1) (first-half-hour signal, Gao et al.).
- V3: trade only when |r_day| > 1%.
- V4: s = r_day / trailing-60-day std of r_day, capped at +/-2 (continuous).

## Costs
1 bp per side (SPY/QQQ spread ~0.3 bp + slippage; IWM same), i.e. 2 bp per trade day.

## Rejection criteria (any one rejects H007)
1. SPY V1 mean net daily return NW t < 2.0.
2. SPY V1 excluding calendar 2020 t < 1.5.
3. SPY V1 break-even cost < 3 bp per side.
4. Neither QQQ nor IWM (V1) has same sign with t >= 1.5.
5. SPY V1 net annualised Sharpe < 0.5.

## Planned robustness follow-up if it passes
Exit at official close vs 15:59; entry at 15:45; regression on day-of-week / FOMC / OPEX days; holdout.
