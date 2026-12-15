# E014: Russell reconstitution index-level flows   (hypothesis H009)
Registered: 2026-12-15T11:15Z, before any results were computed.

## Hypothesis and mechanism
Passive Russell trackers rebalance at the close of reconstitution day (last Friday of June through 2023).
Additions are smaller, less liquid stocks; demand concentrated in that close temporarily lifts small-cap
prices, which then revert. At index level: Russell 2000 vs S&P 500 relative return should be positive into
the recon close and negative over the following days.

## Data
Yahoo ^RUT (from 1987-09) and ^GSPC price indices, 1988 .. 2022 (35 events). Recon day = last Friday of June
(if not a trading day, the previous trading day). Rank day = last trading day of May.

## Rules (all relative returns R = RUT - GSPC, close to close)
## Variants (n_variants = 4)
- V1 (primary): post-recon reversal: short R from recon close to close of recon +5 trading days.
- V2: recon day itself: long R on recon day (close of day -1 to close of recon day).
- V3: pre-positioning drift: long R from rank day close to close of recon day -1.
- V4: post-recon reversal over 10 trading days.
Implementation: IWM vs SPY (or futures) dollar-neutral; 2 bp per side per leg, 8 bp round trip per event.

## Rejection criteria (any one rejects H009)
1. V1 mean net event return t < 2.0 (35 events; t across events).
2. V1 same sign in fewer than 65% of years.
3. V1 mean net return in 2008-2022 <= 0.
4. V1 mean net per event < 25 bp (too small to matter at once-a-year frequency).
