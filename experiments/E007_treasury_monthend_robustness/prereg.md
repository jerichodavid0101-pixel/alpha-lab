# E007: Robustness of Treasury month-end effect (H026 candidate from E006)
Registered: 2026-12-15T04:35Z, before any results were computed. Window frozen: W1 = L-2, L-1, L.
Note: the TLT price-only/ex-dividend diagnostic was already seen (results/E006.md) and is not re-used as a
pass criterion.

## Tests (n_variants = 4)
- R1 Dividend-free instruments: Treasury futures ZN=F (10y) and ZB=F (30y) from Yahoo, 2001..2022, price
  returns. Futures roll in the last days of Feb/May/Aug/Nov (first notice day) and Yahoo's continuous
  series splices there, so EXCLUDE windows in Feb/May/Aug/Nov from R1. Diff test as in E006.
- R2 Same test on EODHD futures/price data if available for ZN/ZB individual contracts (otherwise skip and
  log).
- R3 Other index-tracked bond ETFs, total return with ex-dividend days and the day after removed:
  LQD (IG corporates, Bloomberg index), TIP, GOVT (2012+), AGG.
- R4 Duration-hedged spread: long TLT / short SHY scaled by duration ratio (TLT/SHY ~ 9) during W1 only,
  total return, ex-div days removed, to check whether the effect is a pure long-duration premium timing.

## Pass criteria for freezing as survivor (all must hold)
1. R1: ZN and ZB both positive diff, and at least one with NW t >= 2.0 (excluding roll months).
2. R3: at least 3 of 4 ETFs positive with t >= 1.0.
3. Futures implementation (ZN W1, 1 contract per ~$100k notional, 1 tick = 0.5 bp slippage+fees per side,
   ~2 bps round trip per unit turnover) has positive net mean with break-even cost >= 4 bps.
R2 and R4 are informative only.
