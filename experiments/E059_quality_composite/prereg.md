# E059: Quality / conservative-firm composite   (hypothesis H064)
Registered before any results were computed (see git commit time).

## Honesty note
The three ingredients were chosen AFTER seeing E054 (net issuance), E055 (asset growth) and E057 (gross
profitability): each failed alone, but with the right sign. E056 accruals (wrong sign) is left out. No untouched
US sample remains, so this is a data-mined combination. It counts as a new trial (n_variants added to the total),
and the bar is raised: primary t >= 2.5 instead of 2.0.

## Signal
Each month, for each firm, cross-sectional percentile ranks (within eligible names) of: -net issuance (E054 g),
-asset growth (E055 g), +gross profit / assets (E057). Composite = mean of the available ranks; at least 2 of 3
required. Each ingredient keeps its own point-in-time rules from its experiment.

## Portfolio (E054 machinery, same costs)
Eligible: price >= $5, dollar-volume decile >= 2. Excess vs dollar-volume decile mean, monthly rebalance, equal
weight, 30 bp per side on turnover per leg.
- V1 (primary): long top composite decile, short bottom decile.
- V2: long-only top decile.
- V3: V1 requiring all 3 ingredients.
- V4: V1 within the top-500 dollar-volume names.
n_variants = 4. NW t (3 lags). Months 2011-08 .. 2022-11 (where all ingredient data exist).

## Rejection criteria (any one rejects H064)
1. V1 net NW t < 2.5 (raised bar).
2. V1 net mean <= 0 in 2017-2022.
3. V1 break-even cost < 30 bp per side.
4. V1 net Sharpe below the best single ingredient's V1 net Sharpe (E057: 0.40): the combination must add value.
