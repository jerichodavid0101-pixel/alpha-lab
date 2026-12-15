# Survivors (frozen strategies)

A strategy is listed here as `[S###]` only after passing its pre-registered discovery tests and a
pre-registered robustness follow-up. Rules are frozen at listing; the one holdout look follows.

## [S001] Crypto perp funding carry, BTC+ETH, weekly rebalance  (H012; E004 V1, E005 R2)
Frozen 2026-12-15T03:50Z.
- Each coin: long spot, short USD-M perpetual, equal notional (0.25 of NAV per leg, 2 coins -> gross 1).
- Always on. Legs rebalanced to equal notional every Monday 00:00 UTC. Costs 7.5 bps per unit turnover.
- Return = spot P&L - perp price P&L + funding received.
- Discovery 2020-01..2022-12: CAGR 10.4%, Sharpe 9.9, max DD -0.5%, 2022 +1.0%.
- Known risks not in backtest: venue default (FTX), auto-deleveraging, USDT depeg, margin on short perp.
  Binance.com not available to Canadian residents; implementation needs a permitted venue.
- Holdout look done 2026-12-15 (results/E005_holdout.md): CAGR 3.5% 2023-26, Sharpe high but below
  T-bills (~4.6%) in 3 of 4 years. **Status: survived discovery, fails economic hurdle out of sample.
  Not a paper-trading candidate on its own.**

## [S002] Treasury month-end buying: long Treasuries over the last 3 trading days of each month  (H026; E006 W1, E007)
Frozen 2026-12-15T05:30Z.
- Signal: calendar only. Enter at the close of the 4th-to-last trading day of the month (L-3), exit at the
  close of the last trading day (L). Flat (in cash/T-bills) otherwise.
- S002a: TLT, total return, 2 bps per unit turnover.
- S002b: 10y Treasury futures ZN (1x notional), excluding Feb/May/Aug/Nov windows because of the contract roll
  (live implementation would hold the next contract instead), 2 bps per unit turnover.
- Discovery: TLT +13 bp/day in window vs other days (t 4.1), CAGR 4.3% on top of cash, vol 5.1%, max DD -12.5%;
  ZN +7.3 bp/day (t 4.3) ex-roll, break-even 8 bp. TIP, GOVT, AGG show the same effect (t 3.1-3.6); LQD does not.
- Mechanism note (E007 R4): per unit of duration the short end (SHY) moves as much or more, so this looks like
  broad month-end Treasury demand (index rebalancing plus cash reinvestment), not only long-end extension.
- Holdout look done 2026-12-15 (results/E007_holdout.md): TLT +5.4 bp/day t 0.8, ZN +0.3 bp t 0.1.
  **Status: not confirmed out of sample. Low-conviction paper-trading watchlist only.**
