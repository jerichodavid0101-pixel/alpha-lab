# E010: Insider purchases in liquid stocks, daily event study   (hypothesis H036)
Registered: 2026-12-15T08:15Z, before any results were computed.
H036 is post-hoc (from E009's top-8-decile observation), so the bar is raised (t >= 2.5) and the
construction is deliberately different (daily, entry after filing, market-adjusted).

## Data
SEC purchases (data/panels/insider_purchases_2006_2022.parquet), EODHD daily adjusted prices incl. delisted
(lab.data.eodhd_eod, '<SYM>.US'), Yahoo SPY and IWM. Events 2006-01 .. 2022-09 so 63-day windows end
before 2023.

## Event
Issuer-filing-day: all code-P purchases filed that day for one ticker, total value >= $100k.
Liquid filter (known at entry): at the previous month-end in the panel, close >= $5 and dollar-volume decile
>= 2 (top 80% among close >= $5 stocks).
De-duplication: drop an event if the same issuer had a kept event in the prior 30 calendar days.
Entry: close of the first trading day AFTER the filing date. Exit after H trading days.

## Variants (n_variants = 4)
- V1 (primary): H = 21, abnormal = stock minus SPY.
- V2: H = 63, minus SPY.  V3: H = 21, minus IWM.  V4: H = 21, only filings by an officer whose relationship
  field mentions CEO/CFO/President or Chief, minus SPY.

## Costs
10 bps per side (liquid names) -> 20 bps per event round trip.

## Inference
Calendar-time: average net abnormal return of events entering each month; NW t (3 lags) across months.

## Rejection criteria (any one rejects H036)
1. V1 NW t < 2.5.
2. 2013-2022 V1 t < 1.5.
3. Fewer than 15 events per month on average.
4. Mean net abnormal per event < 0.5%.
5. V3 (IWM-adjusted) t < 2.0.
