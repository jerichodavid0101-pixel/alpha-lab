# Final report (living document; always reflects current best evidence)

Status: campaign in progress. See STATE.md.

1. Executive summary (interim): 25 experiments + 2 holdout looks, 97 variants. No paper-trading candidates yet.
   Calendar effects (month-end rebalancing, turn-of-month) and VIX timing were rejected in discovery.
   Crypto funding carry (S001) passed discovery and robustness (10%/yr 2020-22) but in the locked
   2023-26 holdout earned 3.5%/yr, below T-bills: the inefficiency has been competed away. Treasury
   month-end buying (S002) was very strong 1990-2022 (futures t ~4) but not confirmed in 2023-26 (t 0.8 TLT).
   Stock-level tests on survivorship-free EODHD data (reversal, insider buying) and intraday close momentum
   (Massive minute data) were rejected; insider buying worked until ~2012 and then vanished. Earnings drift
   (54k announcements) and cross-sectional crypto carry were also rejected. Later tests (Russell recon,
   vol-managed exposure, overnight returns, credit-spread lead, ex-dividend) were rejected too. Sector
   betting-against-beta passed discovery (t 2.11) but was a disguised duration bet (alpha vs SPY+TLT t 1.44).
   Quarter-end window dressing in sectors was rejected (E022); a stock quarter-start reversal was real
   in-sample but too noisy to trade (E023). Real-yield timing of gold was too weak (E024),
   and copper/gold did not lead Treasury yields (E025).
2. Hypotheses investigated: see HYPOTHESES.csv
3. Experiments completed: see EXPERIMENTS.csv
4. Rejected strategies: see REJECTED.md
5. Survivors ranked by evidence quality: see SURVIVORS.md
6. Realistic returns and risks after costs: _pending_
7. Reproducible code and data provenance: lab/, experiments/, data/PROVENANCE.csv
8. Remaining uncertainties: _pending_
9. Paper-trading candidates: none confirmed. Low-conviction watchlist: S002a (long TLT last 3 trading days of
   each month); H037 (Russell recon-day small-cap pressure, then 10-day reversal).
10. Recommended next campaign: _pending_
