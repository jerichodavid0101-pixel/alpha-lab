# E019: Post-ex-dividend week underperformance on fresh ETFs   (hypothesis H038)
Registered: 2026-12-15T16:15Z, before any results were computed. H038 came from E018 V3 (post-hoc), so this
test uses only ETFs not in E018 and stricter thresholds.

## Data
Yahoo 2007 .. 2022 (each ETF from inception if later): JNK, EMB, MUB, BND, AGG, IEF, DVY, SDY, SCHD, HDV, XLP,
XLRE, VNQ, BKLN. Ex-dates inferred from adjclose/close jumps (E018 method), cross-checked against Yahoo's
dividend events for 2 tickers.

## Rule (n_variants = 1)
Abnormal total return close(ex-day) -> close(ex-day + 5) minus 5 x trailing-250-day mean daily total return.
Strategy: underweight/short for that window. Cost 4 bp per event round trip (charged against the short).

## Rejection criteria (any one rejects H038)
1. Pooled calendar-time mean abnormal (long sign) NW t > -2.5.
2. 2013-2022 t > -1.5.
3. Fewer than 9 of 14 ETFs with negative mean.
4. Short-side net per event (|abnormal| - 4 bp) < 5 bp.
