# E045: Post-event drift after stand-alone executive-change 8-Ks (item 5.02)   (hypothesis H045)
Registered before any results were computed (see git commit time). Data must be rebuilt (fetch.py) because the
E012 panel kept only item 2.02 filings.

## Hypothesis and mechanism
Item 5.02 8-Ks report departures and appointments of officers and directors. Stand-alone ones (not bundled with
earnings or annual-meeting results) are mostly unplanned departures, which are bad news on average, and
investors under-react to the governance signal, so prices keep drifting down for weeks.

## Data
SEC submissions JSON (data.sec.gov) for the same 3,773 CIKs as E012 (top-1000 dollar-volume panel firms),
2006-2022: every 8-K with its items and acceptance time. Daily prices: EODHD EOD (delisted included), SPY.

## Events
8-K (not 8-K/A) whose items include 5.02 and whose items are a subset of {5.02, 7.01, 8.01, 9.01}; drop events
within 5 trading days of an item 2.02 or 5.07 filing by the same firm; at most one event per firm per 20 days.
Day 0 = acceptance date if accepted before 16:00 ET, else the next trading day.

## Measures
Market-adjusted return (stock minus SPY). CAR over days +1..+20.
- V1 (primary): CAR(+1,+20), all events, t-stat clustered by event month.
- V2: same for events in firms with day-0 abnormal return < -2% (market already reacting negatively).
- V3: calendar-time portfolio: short each event stock from the close of day 0 for 20 trading days, hedged with
  SPY, equal weight across open positions, 10 bp per side per leg; monthly NW t.
- V4: CAR(+1,+60).
n_variants = 4.

## Rejection criteria (any one rejects H045)
1. V1 CAR >= 0 or t > -2.0.
2. V1 2013-2022 CAR >= 0.
3. V3 net mean <= 0 or NW t < 2.0.
4. Day-0 mean abnormal return >= 0 (sanity: events must be bad news on average).
