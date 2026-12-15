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
