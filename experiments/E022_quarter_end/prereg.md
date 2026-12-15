# E022: Quarter-end window dressing and reversal   (hypothesis H010)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
Fund managers report holdings at quarter end and "window dress": they buy quarter-to-date (QTD) winners and
dump losers in the last days of the quarter, then the pressure reverses early in the new quarter. Prediction:
QTD winners beat losers in the last days of a quarter (A) and losers beat winners in the first days of the next
quarter (B). Non-quarter month ends are the placebo: the effect should be weaker there.

## Data
Yahoo adjusted closes, 9 SPDR sectors (XLB XLE XLF XLI XLK XLP XLU XLV XLY), available history to 2022-12
(XLP/XLU from 2002). EODHD survivorship-free monthly stock panel (data/panels/us_monthly.parquet), 2000-2022.

## Rules
L = last trading day of the month; F1 = first trading day of next month.
- V1 (A, primary): at close L-5 of each quarter-end month (Mar/Jun/Sep/Dec), rank sectors by return from the
  prior quarter-end close to L-5 close. Long top 3, short bottom 3, equal-weight, dollar-neutral, hold the
  closes L-4..L (5 days). Cost 3 bp per unit turnover (enter and exit = 4 units per event -> 12 bp... charged
  as 3 bp x gross turnover).
- V2 (B, primary): at close L of each quarter-end month, rank by full-quarter return. Long bottom 3, short top 3,
  hold F1..F5. Same costs.
- V3 (B in stocks): monthly panel, top 1000 by dollar volume with price >= $5. At each month end, decile sort
  on the past 3-month return; loser-minus-winner next-month return. Test the difference between quarter-start
  months (Jan/Apr/Jul/Oct) and other months.
- V4 placebo: V1 and V2 rules applied at non-quarter month ends.
n_variants = 4.

## Pass criteria (H010 is a candidate if V1 or V2 meets all of its own; otherwise rejected)
1. Mean net return per event > 0 with NW t >= 2.0 (events are quarters; lags 2).
2. 2013-2022 mean > 0.
3. Quarter-end mean minus placebo (V4, same rule) mean > 0 with t >= 1.5 (Welch).
V3 is supporting evidence only: report the quarter-start minus other-month difference and t.
