# E028: Commodity ETF roll pressure   (hypothesis H008)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
Large front-month commodity funds (USO, UNG) and GSCI trackers roll on predictable days (GSCI: business days
5-9 of the month; USO/UNG historically over a similar window ~2 weeks before expiry). Their selling of the
front contract and buying of the next depresses the front relative to deferred contracts in the roll window.
Prediction: the front-month fund underperforms its 12-month-strip sibling (USL, UNL), which barely rolls,
during the roll window.

## Data
Yahoo adjusted closes: USO (2006+), USL (2007-12+), UNG (2007+), UNL (2010+), to 2022-12.

## Rules
Business day k of each month counted from the first trading day (k=1). Spread return s = r(strip) - r(front).
- V1 (primary): long USL / short USO, equal notional, from the close of day 4 to the close of day 9 (holds
  days 5-9). One event per month.
- V2: same for UNL / UNG.
- V3: pre-roll front-running window, close of day 0 (last day of prior month) to close of day 4.
- V4: daily diff test, V1 pair: OLS of daily s on a day-5..9 dummy (HAC, 5 lags).
Costs per event: 4 units of turnover (enter and exit both legs); 2 bp per unit on USO/UNG legs and 10 bp on
the thin USL/UNL legs, i.e. 24 bp per event.  n_variants = 4.

## Rejection criteria (any one rejects H008)
1. V1 net mean per event <= 0 or NW t < 2.0 (lags 2).
2. V1 2013-2022 net mean <= 0.
3. V2 gross mean <= 0 (mechanism must show in a second commodity).
4. V4 window dummy t < 2.0.
