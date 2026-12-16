# EF-014 Mosaic Signals: pre-registered protocol (frozen 2026-12-16, before any outcome was computed)

**Ask (Jericho, 2026-12-16):** build ~50 powerful *mosaic* hypotheses (several conditions combined) that are
rare per stock (~1 in 1,000 stock-days) but fire somewhere in the US market almost every day; test them and
keep improving them daily. Same discipline as EF-013. No purchases, no real trades, no fabricated data.

## Data (free / already-authorised only)
- Massive (Polygon) grouped daily bars, every US-listed stock, 2016-12-19 onward (plan limit), raw and
  split-adjusted. Universe = tickers ever typed CS or ADRC (incl. delisted), minus symbols currently an ETF/warrant/etc.
- Massive short interest (bi-monthly, from 2017-12-29; used only 8 business days after settlement = publication lag).
- Massive dividends (declaration date used as the known date; records without a declaration date are not used
  as announcement events; declaration coverage falls from ~95% (2017-18) to ~25% (2023-25), so dividend
  hypothesis frequencies are not stationary) and splits (execution date).
- SPY bars from the same feed; VIX from Yahoo.
- **Blocked:** fundamentals and earnings calendars (Massive plan returns "not entitled"), SEC filings and Form 4
  insider trades (sec.gov not on this network's allowlist), options flow. Earnings/news are proxied by
  gap + volume shocks. These families can be added as v2 hypotheses if sec.gov is allowed.

## Trade definition
Signal after the close of day t (features use only data <= t). Enter at the open of t+1, exit at the close of
t+H (H = 5 or 20, fixed per hypothesis). A ticker cannot re-fire within its own holding window. If a stock
stops trading, exit at its last close (no delisting return: a known bias that flatters longs on failing names).
Windows containing a >5x or <1/5 day-over-day close jump (ticker reuse / bad print) are dropped.
Base universe filter on day t: valid bar, raw close >= $3 (unless stated), 20-day average dollar volume >= $1M, >= 260 days of history.

## Outcome
Primary metric: direction-signed **excess return** = stock return minus the equal-weight return of the whole base
universe over the same window, **net of costs**: 10 bp round trip, +10 bp if ADV < $10M, +20 bp if price < $5;
shorts pay +2 bp/day borrow. Dividends are not included in returns (split-adjusted only).

## Partitions (by signal date; a trade must exit inside its own partition = purge)
- DEV 2018-01-02 .. 2021-12-31 (screening, 50 tests)
- VAL 2022-01-03 .. 2023-12-29 (confirmation of DEV survivors)
- HOLD 2024-01-02 .. 2026-12-15 (locked; one look, only for VAL survivors, after freezing)
- FORWARD from 2026-12-16 (daily paper tracking; never used for selection of the version being tracked)

## Statistics and decision rules
Signals are averaged per signal day; the t-statistic is Newey-West with H lags across signal days (handles
cross-sectional clustering and overlap). One-sided p in the hypothesis direction.
1. DEV: >= 100 trades, mean net excess > 0, Benjamini-Hochberg FDR q = 0.10 across all 50 -> PROMISING-DEV.
2. VAL: DEV survivors only; mean net excess > 0 and Holm-corrected one-sided p < 0.05 -> VALIDATING.
3. HOLD: VAL survivors only, single look; mean net excess > 0 and p < 0.05 -> VALIDATED HISTORICALLY.
4. Anything else: REJECTED (sign wrong / clearly negative) or INCONCLUSIVE (right sign, not significant, or < 100 trades).
Labels: BLOCKED / REJECTED / INCONCLUSIVE / PROMISING / VALIDATED HISTORICALLY / FORWARD VALIDATED.
Forward validation: >= 60 forward trades, mean net excess > 0, one-sided p < 0.10.

## Daily refinement (see REFINEMENT_PROTOCOL.md)
New versions get new IDs (H07.v2), are registered before their outcomes are computed, may be screened on
DEV and VAL only (never on HOLD after its first use, never on forward data), and are then judged on forward data only.
