# E005: Robustness of funding carry (H012 candidate from E004)
Registered: 2026-12-15T02:40Z, before any results were computed. Rules for the carry are frozen from E004 V1.

## Tests (n_variants = 4; each is a robustness check, not a new search)
- R1 Broad universe: all USD-M perps with Binance monthly data starting by 2020-06 among
  BTC ETH BNB XRP ADA LTC LINK BCH EOS TRX XLM ETC DOT DOGE SOL (including later-delisted names if files
  exist), equal weight among available coins, always on, 2020-07 .. 2022-12.
- R2 Weekly rebalancing of the two legs back to equal notional each Monday, costs 7.5 bps per unit turnover,
  BTC+ETH; plus a stress case with 15 bps.
- R3 Regulated-venue proxy: CME BTC futures basis carry. Long BTC-USD (Yahoo) and short BTC=F front month,
  using Yahoo continuous front-month closes, 2018-01 .. 2022-12. Note: continuous series roll jumps bias this
  test; report and treat it as indicative only.
- R4 Sub-period: 2022 alone and 2021-07 .. 2022-12 (after the bull peak) Sharpe and return vs 3-month
  T-bill (FRED DTB3).

## Pass criteria for freezing as survivor (all must hold)
1. R1 net Sharpe >= 2 and CAGR >= 4%.
2. R2 net CAGR >= 4% at 7.5 bps and >= 3% at 15 bps.
3. R4: the post-peak period's return exceeds the T-bill return over the same period.
If R3 is unusable it is logged as a limitation and does not decide the verdict.
