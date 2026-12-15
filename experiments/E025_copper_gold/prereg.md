# E025: Copper/gold ratio as a lead for Treasury yields   (hypothesis H016)
Registered before any results were computed (see git commit time).

## Hypothesis and mechanism
Copper prices growth expectations, gold prices fear/real rates. Commodity traders react to growth news faster
than the Treasury market reprices term premia, so a rising copper/gold ratio should lead rising 10y yields
(falling Treasury prices) the following month.

## Data
Yahoo continuous futures HG=F (copper) and GC=F (gold), 2001-2022; Yahoo IEF (7-10y Treasury ETF, 2002-07+);
Yahoo ZN=F (10y note future); FRED DGS10 and DTB3.

## Rules
Signal at month end a: past-1-month change in log(HG/GC). Next month:
- V1 (primary): short IEF if the signal > 0, long IEF if < 0; IEF return in excess of DTB3; 2 bp per unit
  turnover.
- V2: same with past-3-month signal.  V3: V1 on ZN=F (excess return already; 2 bp).
- V4: predictive regression of next-month DGS10 change (bp) on the 1m signal (slope should be > 0).
n_variants = 4.

## Rejection criteria (any one rejects H016)
1. V1 net mean NW t < 2.0 (lags 3).
2. V1 2013-2022 mean <= 0.
3. V1 alpha vs IEF excess return t < 1.5.
4. V3 mean <= 0 or V4 slope <= 0.
