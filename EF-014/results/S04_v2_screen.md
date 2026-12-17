# S04: batch v2 screen (H51-H62, SEC insider and filing mosaics), 2026-12-17

Rules (HYPOTHESES_V2_SPEC.md): DEV 2018-2021 needs n >= 100, mean net excess > 0 and one-sided p <= 0.10/12 = 0.0083; VAL 2022-2023 only for DEV survivors (Holm 0.05). HOLD never used: the panel was cut at 2024-01-31 before any v2 trade was computed.

Mean net excess = direction-signed 20-day return minus the equal-weight universe, after costs. Rate = signals per 1,000 eligible stock-days; coverage = share of DEV trading days with at least one signal. t = Newey-West over signal-day means (20 lags); p one-sided.

**Result: no hypothesis passed DEV, so VAL was not opened for any of them.** H53.v1 is INCONCLUSIVE (right sign, DEV p 0.03) and is forward-tracked; the other 11 are RETIRED.

| ID | Name | Dir | DEV n | Rate /1000 | Coverage | Mean net xs | Median | Win | t | p | Years + | Decision |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H51.v1 | Insider cluster buy into weakness | L | 989 | 0.333 | 38% | -0.58% | -0.76% | 47% | 0.16 | 0.435 | 2/4 | RETIRED |
| H52.v1 | CEO/CFO buys the dip | L | 333 | 0.112 | 20% | -1.07% | -0.45% | 49% | 0.39 | 0.348 | 3/4 | RETIRED |
| H53.v1 | Insider buy vs crowded short | L | 2127 | 0.716 | 72% | +0.35% | -0.11% | 49% | 1.86 | 0.032 | 3/4 | INCONCLUSIVE |
| H54.v1 | Insider buy at the 52w low | L | 1316 | 0.443 | 35% | -1.13% | -0.58% | 46% | 0.60 | 0.274 | 3/4 | RETIRED |
| H55.v1 | First insider buy in 2 years | L | 297 | 0.100 | 22% | +0.05% | -0.97% | 44% | 0.02 | 0.491 | 1/3 | RETIRED |
| H56.v1 | Insider cluster selling into a spike | S | 823 | 0.277 | 40% | -0.29% | +0.14% | 51% | 0.57 | 0.284 | 2/4 | RETIRED |
| H57.v1 | Revenue acceleration breakout | L | 1876 | 0.631 | 42% | +0.24% | -0.71% | 47% | 0.79 | 0.216 | 2/4 | RETIRED |
| H58.v1 | Profit turn | L | 523 | 0.176 | 23% | -1.22% | -1.55% | 43% | -0.35 | 0.637 | 2/4 | RETIRED |
| H59.v1 | Dilution shock | S | 1340 | 0.451 | 33% | -1.05% | -0.06% | 50% | 0.32 | 0.375 | 1/4 | RETIRED |
| H60.v1 | Late filer | S | 350 | 0.118 | 13% | -1.30% | +0.47% | 52% | -0.68 | 0.752 | 2/4 | RETIRED |
| H61.v1 | Insider buy in an oversold dividend payer | L | 1985 | 0.668 | 52% | -1.10% | -0.53% | 47% | 0.49 | 0.313 | 3/4 | RETIRED |
| H62.v1 | Insider buys after a crash gap | L | 513 | 0.173 | 23% | -0.18% | -1.24% | 46% | 0.15 | 0.440 | 1/4 | RETIRED |

Note: t and p are computed on signal-day averages, the mean column is the per-trade average, so they can disagree in sign (e.g. H52, H54: a few large losing trades on busy days). The decision uses both (per-trade mean > 0 and p).

Data: SEC Insider Transactions Data Sets 2017Q1-2026Q1 (590,230 filing-owner rows with an open-market buy or sale; 187,020 with a purchase), Financial Statement Data Sets 2017Q1-2026Q3 (232,179 10-Q/10-K filings), EDGAR form index NT notices (23,953). Plainest-reading choices are listed in scripts/hypotheses_v2.py and scripts/sec_features.py; one data-forced substitute: FSDS carries almost no dei share counts, so H59 uses us-gaap CommonStockSharesOutstanding where dei is missing.
