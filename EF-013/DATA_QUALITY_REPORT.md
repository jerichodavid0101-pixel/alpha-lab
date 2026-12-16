# EF-013 data quality report

Scripts: `scripts/a01_data_quality.py` (results/A01_data_audit.md), `scripts/r01_reproduce.py`.

## Findings
1. **Reproduction convention.** The original report's numbers are matched exactly only with exchange-reported
   (split-adjusted, NOT dividend-adjusted) closes for the signal. Both Yahoo and Massive raw closes give the same
   35 trades and the same statistics to the 4th decimal.
2. **Dividend artefact in the signal (material).** On IWM ex-dividend days the raw IWM close drops by the dividend,
   which manufactures relative "underperformance". 2000-2026: raw closes give 451 signals, total-return closes 443.
   11 raw-only signals all fall on IWM ex-dates (e.g. 2026-06-15, 2024-12-17); 3 adjusted-only signals fall on SPY
   ex-dates (e.g. 2025-09-19). In 2025-26 this swaps one trade each year: with total-return closes 2026 becomes
   16 trades, +0.304%. V1.0 keeps raw closes (frozen); A14 tests the total-return signal (DEV +0.134% vs +0.112%).
3. **Yahoo vs Massive (2017-2026, 2,501 common days).** Closes agree within 5 bp on all but 1 day (2017-03-20,
   7.9 bp). Opens differ by > 5 bp on 10 IWM days and 18 SPY days (max 101 bp, 2017-12-05), all in 2017. Opening
   prints are the least reliable field; open-to-close returns from minute bars differ from daily-bar open-to-close by
   a median 1.7 bp.
4. **Massive day-bar date labels.** Massive daily timestamps fall on 23:00 ET of the prior day in some periods;
   naive conversion shifted bars by one day (a Sunday "trading day" appeared). Fixed by labelling with UTC + 12 h.
   Any earlier Edgefield work that used Massive daily bars this way should be re-checked.
5. **Stale opens in early Yahoo data.** IWM open equals the prior close on 99 days, 35 of them in 2001-2002
   (SPY 60 days). For those days open-to-close equals close-to-close, so early DEV results are slightly noisy.
6. **Bad volumes.** Yahoo IWM volume is implausibly low on 7 days (2008-03/04/07, 2019-07-30 = 1,200 shares).
   Relative-volume features on those days are wrong; they do not coincide with signal days except by chance.
7. **Calendar.** IWM and SPY calendars match exactly. Closures present as expected (2001-09-11..14, 2012-10-29/30,
   2018-12-05, 2025-01-09). Largest gap 7 days (9/11).
8. **Splits.** IWM 2:1 on 2005-06-09 (Yahoo OHLC already split-adjusted). No other splits in IWM/SPY.
9. **Auction prices.** Neither source labels the official opening/closing auction print. Daily "open" is the
   consolidated first trade or the primary-listing open depending on vendor. Not verifiable without paid data (BLOCKED).
10. **Transaction-cost assumption.** 10 bp round trip is conservative for IWM: the quoted spread is about 1 cent on a
   ~US$255 share (~0.4 bp per side). A realistic all-in RT is ~2.5-5 bp at CAD 25k+ (results/X01_capital.md).
11. **Statistics in the original report.** All quoted 2025-26 figures reproduce, including drawdown (2.39%, compounded
    closed-trade equity) and the 2025-04-09 trade (+9.72% net). No calculation errors found.
