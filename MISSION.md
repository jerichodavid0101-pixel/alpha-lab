# Mission

Discover genuinely profitable, repeatable, executable market inefficiencies supported by rigorous
empirical evidence. Objective is discovery, not confirmation. "Nothing survived" is a valid outcome.

Full mandate from Jericho (2026-12-13) is summarised below; the operating defaults were chosen on
2026-12-14 when Jericho said "do whats best".

## Operating defaults (binding)
- **Free data only**: Yahoo chart API, FRED, SEC EDGAR, Kenneth French library, Binance public data,
  Stooq. No paid data, compute, APIs or plan upgrades without asking Jericho.
- **No trading of any kind**: no brokerage credentials, no real orders, no paper orders.
- **Locked holdout**: all data from **2023-01-01 onward** is untouched validation. It is used only once
  per frozen survivor via `lab.evaluate.evaluate(..., holdout=True)`, which logs to HOLDOUT_LOG.md.
- **Relay**: an hourly scheduled session reads STATE.md, runs the next experiment, commits to the lab
  branch, and hands off. Blockers are logged and skipped. One daily summary to Jericho (America/Toronto).
- No credentials exposed, no access-control bypassing, no nonpublic information.

## Research priorities (starting points, not limits)
Forced buying/selling, institutional constraints, liquidity imbalances, information delays,
regulatory/corporate events, behavioural biases, microstructure, cross-asset links, predictable capital
flows, combinations of independent signals.

## Experimental standards
1. Register hypothesis, rules, data, metrics and rejection criteria (prereg.md) **before** running.
2. Point-in-time data; control look-ahead, survivorship, costs, slippage, liquidity, multiple testing.
3. Discovery data < 2023-01-01. Internal split: early vs late discovery to check decay.
4. Report expectancy, drawdown, sample size, uncertainty (bootstrap CI, Newey-West t, deflated Sharpe),
   regime robustness, execution feasibility, net profitability, break-even cost.
5. Be ruthless: no rescuing failures with filters. Preserve negative results in REJECTED.md.

## Deliverables at completion (FINAL_REPORT.md)
Executive summary; all hypotheses; all experiments; rejections with reasons; survivors ranked by
evidence quality; realistic returns/risks after costs; reproducible code + provenance; uncertainties;
paper-trading candidates; next campaign.
