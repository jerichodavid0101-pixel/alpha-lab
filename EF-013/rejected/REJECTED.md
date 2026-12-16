# EF-013 permanent record of failures

| ID | Hypothesis | Decisive numbers | Verdict |
|---|---|---|---|
| V1.0 | Baseline: IWM rel ≤ −1% vs SPY → long next open→close | 2000-2024 n 416, net −0.013%/trade (t −0.14); VAL −0.04%, HOLD −0.19% (t −1.43); 2025-26 +0.46% (t 1.46) | REJECTED historically. 2025-26 looks like a lucky stretch: dropping 2025 turns the 27-year mean negative |
| A01-A14 | Thresholds 0.5–3%, z-scores, total-return signal | No DEV variant t ≥ 2; bigger thresholds raise the mean but n collapses (2%: n 17) | REJECTED / INCONCLUSIVE |
| B02-B08 | Multi-day, ratio deviation, beta residuals, correlation breaks | Best B04 t 1.26 | INCONCLUSIVE |
| C/D/J filters | Market, vol, rates, credit, volume, close location, calendar | Best DEV t 1.71 (D03); below the bar after 79 trials | INCONCLUSIVE |
| E01-E09 | Intraday entries 09:35…15:00, stabilisation entry (2017-26) | All between −0.08% and +0.03%; none t > 0.4 | REJECTED |
| F01-F06 | Intraday exits 15 min…midday | All negative (t −1.4 to −3.2): the first hour after entry is weak | REJECTED |
| F03-F10 | Multi-day holds 3/5/10 days | F10 DEV +0.87% but max DD −45% and overlaps the 2008-09 bounce | INCONCLUSIVE, rejected on risk |
| G01-G05 + minute-path stops | Fixed/ATR stops, targets | Every stop lowers the mean (daily and true minute path) | REJECTED |
| H01-H08 | V1.0 rule on IJR, VTWO, VB, SCHA, MDY, IWN, IWO, ^RUT | All negative before 2025 (−0.01% to −0.20%) | REJECTED: does not generalise |
| H-lev | IWM signal traded in TNA (3x) | 2008-11+: TNA +0.47% gross vs IWM +0.18% (2.6x, not 3x); worst trade −19.7% | REJECTED (base has no edge; leverage only scales noise and tail) |
| I01-I03 | Long IWM / short SPY, beta-neutral, 5-day pair | DEV −0.13% (t −1.86), −0.14% (t −2.03), +0.02% | REJECTED: no relative reversal |
| K01, K02, K06 | Continuation; SPY instead of IWM; mirror (IWM outperformance) | −0.31% (t −1.97); +0.04%; −0.20% | REJECTED |
| K11 | Signal predicts volatility | Vanishes after VIX/own-vol controls in 3 of 4 partitions | REJECTED as incremental information |
| W01 filters | Pre-entry filters to cut catastrophic losers | Catastrophic losers and exceptional winners share the same setup (high VIX, deep drawdown). No DEV filter kept winners and cut losers out of sample | REJECTED |
| C1 (V2.0-C1) | Joint stress: rel ≤ −1% AND SPY ≤ −1% | DEV +0.80% (t 2.30); VAL n 8 +0.25%; HOLD n 35 +0.19% (t 0.65), CI90 [−0.27, +0.65], ex-top-3 −0.12%, deflated Sharpe 0.09 | FAILED validation; kept as PROMISING (weak), forward-tracked only |
| C2 (V2.0-C2) | C1 + VIX ≥ 25 | VAL n 0 | FAILED (untestable on VAL) |
