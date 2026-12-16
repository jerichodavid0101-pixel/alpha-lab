# EF-013 research mandate (condensed record)

Issued by Jericho on 2026-12-16 in the Project Edgefield thread "Validate EF-013 small-cap reversal edge".
The full text lives in that thread; this file records every binding requirement.

- Objective: decide whether EF-013 (Small-Cap Relative Weakness Reversal) has a genuine, persistent,
  exploitable edge; try to disprove it before improving it; abandon weak hypotheses.
- Preserve an immutable V1.0 baseline (BASELINE_V1.0.md); every change gets its own experiment ID and version.
- Reproduce the 35 reported 2025-26 trades and audit data conventions (raw vs adjusted, dividends, corporate
  actions, sessions, timestamps, auctions, holidays, providers, costs, statistics).
- Longest reliable IWM/SPY history (2000+); separate pre-2025 replication, exposed 2025-26, and forward data;
  partition unexamined history into development / validation / locked holdout BEFORE looking at outcomes.
- Investigate regimes (dot-com, GFC, euro crisis, 2015-16, 2018, COVID, 2022, vol regimes).
- Mechanism research (flows, ETF creation/redemption, Russell recon, dealer hedging, opex, futures, liquidity,
  deleveraging, month/quarter-end, rates, credit, shorting, auctions, overnight information, risk-off,
  fundamentals) with evidence graded as documented / plausible inference / unsupported.
- Event-level trade anatomy with point-in-time features only; winners vs losers; ablation.
- Up to 100 meaningful experiments across families A-J plus alternative hypotheses; no filler experiments.
- Statistical validation: chronological splits, walk-forward, purging, block bootstrap, multiple-testing
  correction, deflated Sharpe, parameter/regime stability, outliers, leave-one-year-out, placebo, matched
  controls, tail risk. Register every hypothesis; never report only the best; never re-optimise on a holdout.
- Metrics per experiment (sample, frequency, win rate, expectancy gross/net, payoff, PF, median, DD, streaks,
  Sharpe, Sortino, MAE/MFE, tails, ES, CIs, cost sensitivity, ex-outlier performance).
- Costs 1/5/10/20/30/50 bp; practical economics at CAD 10k/25k/50k/100k. No real trades, no purchases.
- Decision labels: BLOCKED / REJECTED / INCONCLUSIVE / PROMISING / VALIDATED HISTORICALLY / FORWARD VALIDATED.
- Persistent EF-013/ structure, reproducible scripts, dataset hashes, CHECKPOINT.md after each experiment.
- Final report answering 14 questions, ranked leaderboard, permanent record of failures; terminate the branch
  if there is no reliable edge.
