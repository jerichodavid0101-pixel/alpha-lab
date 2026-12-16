# EF-013 literature review

Graded: D = documented in peer-reviewed research, P = plausible inference, S = speculation. Citations were
checked against bibliographic records (EconPapers/NBER/publisher) on 2026-12-16.

| Topic | Key finding | Bearing on EF-013 |
|---|---|---|
| Short-term reversal as liquidity provision — Nagel (2012), *Evaporating Liquidity*, RFS 25(7) 2005-2039, doi:10.1093/rfs/hhs066 | Reversal returns proxy for the return to supplying liquidity; expected returns rise sharply with VIX and in crises (2007-09) because intermediaries withdraw (D) | Matches what we see: V1.0 only earns in high-VIX / market-crash days (VIX>=30 bucket, C1), and nothing in calm years |
| Funding liquidity spirals — Brunnermeier & Pedersen (2009), RFS 22(6) 2201-2238, doi:10.1093/rfs/hhn098 | Margin constraints make market liquidity collapse with volatility; risky, illiquid assets fall most; prices rebound once forced selling stops (D) | Explains why small caps underperform on stress days (higher beta, lower liquidity) and why bounces follow; it is a market-wide, not a relative, mechanism (P) |
| Overnight vs intraday returns — Lou, Polk & Skouras (2019), JFE 134(1) 192-213, doi:10.1016/j.jfineco.2019.03.011 | Reversal profits are earned overnight; many anomalies split with opposite signs across overnight and intraday (D) | V1.0 trades intraday only and gives up the overnight leg; we find the overnight gap after signals is slightly negative (−0.08%, 2017-26) |
| Intraday momentum from hedging — Baltussen, Da, Lammers & Martens (2021), JFE 142(1) 377-403, doi:10.1016/j.jfineco.2021.04.029 | Short-gamma hedging by option dealers and leveraged ETFs pushes the last 30 minutes in the direction of the day, reverting over following days (D) | A plausible channel for signal-day close weakness and next-day partial reversal (P). Not testable here: options positioning data BLOCKED |
| ETFs and non-fundamental volatility — Ben-David, Franzoni & Moussawi (2018), JF 73(6) 2471-2535, doi:10.1111/jofi.12727 | ETF ownership raises stock volatility and negative autocorrelation via arbitrage of ETF liquidity shocks (D) | Supports temporary price pressure in IWM constituents (P); creation/redemption data BLOCKED, so we could not test it directly |
| Russell reconstitution — Madhavan (2003), FAJ 59(4) 51-64 | Reconstitution creates transitory price pressure plus permanent membership effects; supplying immediacy is profitable but risky (D) | June recon window signals: n 5 in DEV, −0.31% (J05); no evidence the edge is a recon artefact |
| Lehmann (1990, QJE); Jegadeesh (1990, JF) | Weekly/monthly cross-sectional reversal in individual stocks (D) | Cross-sectional stock reversal is a different object from an index-vs-index daily spread; the alpha-lab E008/E031 tests already rejected the monthly stock version after costs |

Not reviewed in depth (no free full text / out of scope): proprietary sell-side notes on small-cap ETF flows; Unusual
Whales' own methodology. Treat any claim about dealer gamma or ETF flows driving IWM day-to-day as **P or S**
until positioning data is available.
