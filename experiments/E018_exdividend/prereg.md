# E018: Ex-dividend effects in income ETFs   (hypothesis H017)
Registered: 2026-12-15T15:15Z, before any results were computed.

## Hypothesis and mechanism
Dividend-capture and income-seeking investors buy just before ex-dates and sell after; tax clienteles
make the ex-day drop differ from the dividend. Prediction: positive abnormal total return in the days
before the ex-date (buying pressure) that reverses afterwards.

## Data
Yahoo daily open/close/adjclose 2003 .. 2022: HYG, LQD, TLT, PFF (monthly payers), SPY, VYM, XLU (quarterly).
Ex-dates and amounts inferred from jumps in adjclose/close: D = close_{t-1} * (1 - f_{t-1}/f_t), f = adjclose/close.

## Rules
Abnormal total return = asset total return minus the asset's own trailing 250-day mean daily total return
(constant-mean model), summed over the window.
## Variants (n_variants = 4)
- V1 (primary): pre-ex window, buy at close of day -6, sell at close of day -1 (cum-dividend).
- V2: ex-day, close -1 to close 0.  V3: post-ex, close 0 to close +5.  V4: ex-day open to close 0.
Costs: 2 bp per side (4 bp per event).

## Rejection criteria (any one rejects H017)
1. V1 pooled mean net abnormal return across all events: t < 2.5 (events clustered by date -> t from monthly
   calendar-time means, NW 3 lags).
2. V1 2013-2022 t < 1.5.
3. Fewer than 4 of 7 ETFs with positive V1 mean net.
4. V1 mean net per event < 3 bp.
