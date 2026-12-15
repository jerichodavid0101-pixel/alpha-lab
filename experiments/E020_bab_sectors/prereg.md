# E020: Betting-against-beta in sector ETFs   (hypothesis H024)
Registered: 2026-12-15T17:15Z, before any results were computed.

## Hypothesis and mechanism
Leverage-constrained investors tilt toward high-beta assets instead of levering, so high-beta sectors are
overpriced and earn less per unit of beta (Frazzini-Pedersen). A beta-neutral long low-beta / short
high-beta sector portfolio should earn a positive premium.

## Data
Yahoo adjusted closes, SPDR sectors XLB XLE XLF XLI XLK XLP XLU XLV XLY and SPY, 1999-01 .. 2022-12.

## Rules
Month-end: trailing 252-day daily beta vs SPY (needs 200 obs). Rank 9 sectors by beta.
Long the 3 lowest-beta, short the 3 highest, equal weight within legs, each leg scaled by 1/(leg beta) so the
portfolio is beta-neutral (BAB construction). Hold one month. Costs 3 bp per unit turnover.
## Variants (n_variants = 4)
- V1 (primary): 3 vs 3, 252d beta.  V2: 2 vs 2.  V3: 126d beta.  V4: rank-weighted all 9 (BAB weights).

## Rejection criteria (any one rejects H024)
1. V1 monthly net mean NW t < 2.0.
2. V1 2013-2022 mean <= 0.
3. V1 net Sharpe < 0.4.
4. V1 alpha vs SPY monthly regression t < 1.5 (beta-neutrality check).
