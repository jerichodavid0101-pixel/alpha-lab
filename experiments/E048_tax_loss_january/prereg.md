# E048: Tax-loss selling January reversal in liquid losers   (hypothesis H051)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
Investors sell year-to-date losers in December to realise tax losses; the selling pressure ends at year end and
prices rebound in January. The classic effect lives in micro-caps; the question is whether it survives in
stocks liquid enough to trade, after costs, in recent decades.

## Data
EODHD survivorship-free US monthly panel 2000-2022 (data/panels/us_monthly.parquet). Januaries 2001-2022 (22
observations); holdout Januaries 2023+ excluded.

## Construction (E009 machinery)
At each December month-end close: eligible = price >= $5, next-month return available, dollar-volume decile
(month-end close x volume) >= 2 (drop the two smallest deciles). Losers = bottom decile of calendar-year return
(previous December close to this December close) among eligible names. Hold January, equal weight. Excess return
= stock minus the equal-weight mean of its dollar-volume decile. Cost 30 bp per side, full turnover (60 bp/yr).
- V1 (primary): as above.
- V2: losers restricted to dollar-volume deciles 5-9.
- V3 placebo: same construction formed at every non-December month-end (trailing 12-month loser decile, hold one
  month); V1 minus the V3 average month should be positive.
- V4: all dollar-volume deciles (includes micro-caps), for comparison with the literature only.
n_variants = 4. t-stats: plain t across years (one observation per year).

## Rejection criteria (any one rejects H051)
1. V1 net mean excess t < 2.0.
2. V1 net mean <= 0 over 2012-2022.
3. V1 minus V3 placebo mean: Welch t < 2.0.
4. Fewer than 20 names on average in V1.
