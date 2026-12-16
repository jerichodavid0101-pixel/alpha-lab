# EF-013 V1.0 — Small-Cap Relative Weakness Reversal (IMMUTABLE BASELINE)

Frozen: 2026-12-16 (UTC), from Jericho's EF-013 mandate. This file must never be edited. Any change
is a new experiment ID and version (see EXPERIMENT_LEDGER.csv).

Source note: the original Unusual Whales–based EF-013 report was NOT available to this session (no
copy in the alpha-lab repo, project files, or the project's earlier chats). The spec below is taken
verbatim from the mandate message; the reported statistics are the targets the mandate quotes.

| Item | Value |
|---|---|
| Trading instrument | IWM |
| Reference instrument | SPY |
| Timeframe | Daily |
| Signal | IWM underperforms SPY by >= 1.00 percentage point, close-to-close |
| Entry | Next session's open |
| Exit | Same session's close |
| Direction | Long |
| Stop-loss | None |
| Costs | 10 bp round trip, subtracted from each trade |

```
iwm_return = IWM_close[t] / IWM_close[t-1] - 1
spy_return = SPY_close[t] / SPY_close[t-1] - 1
relative_return = iwm_return - spy_return
if relative_return <= -0.01:
    net_return = IWM_close[t+1] / IWM_open[t+1] - 1
    net_return -= 0.001
```

Implementation decisions frozen with V1.0 (the spec is silent on them):
- Prices: exchange-reported (split-adjusted, NOT dividend-adjusted) daily closes, as a price chart shows.
  Signal sensitivity to dividend-adjusted closes is audited separately (A-series, DATA_QUALITY_REPORT.md).
- Trades never overlap (1-day hold). Consecutive signal days each produce a trade.
- Metrics are per-trade, equal size, no compounding unless stated; drawdown is on compounded closed-trade equity.

## Reported results to reproduce (from the mandate, not independently verified)
- 35 trades total: 2025 = 18 trades, +0.6917% mean net; 2026 = 17 trades, +0.2120% mean net
- 2026 payoff ratio 1.95, profit factor 1.73, max closed-trade drawdown 2.39%
- 2025-04-09 trade ≈ +9.72%
