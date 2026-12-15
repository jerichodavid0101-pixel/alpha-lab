# E009: Insider purchase clusters   (hypothesis H014)
Registered: 2026-12-15T07:15Z, before any results were computed.

## Hypothesis and mechanism
Open-market purchases by insiders (unlike sales, which have many liquidity/diversification motives) are
mostly information- or valuation-driven. When several insiders buy within a short window, the signal is
stronger. Markets incorporate Form 4 information slowly, especially in smaller, less covered firms.

## Data
SEC DERA Insider Transactions Data Sets (Form 3/4/5), quarterly zips 2006q1..2022q4 (holdout quarters not
downloaded). Use Form 4, non-derivative transactions with TRANS_CODE = 'P' (open-market purchase),
TRANS_ACQUIRED_DISP_CD = 'A', price > 0. Public date = FILING_DATE. Issuer ticker = ISSUERTRADINGSYMBOL.
Prices: committed EODHD survivorship-free month-end panel (data/panels/us_monthly.parquet).

## Signal
Cluster event for issuer i in month t: >= 2 distinct reporting owners (RPTOWNERCIK) with purchases
FILED in calendar month t, total purchase value (shares x price) >= $100k. Entry at the close of the last
trading day of month t (all filings are public by then; the delay makes this conservative).

## Portfolio
Each month-end t: hold all issuers with a cluster event in months t-H+1..t (equal weight), for H months
(overlapping). Eligible: in the panel with close >= $5 at t and a valid next-month return.
Excess return: stock return minus the equal-weight mean return of all eligible stocks (close >= $5) in the
same month-end dollar-volume decile (size/liquidity control).

## Variants (n_variants = 4)
- V1 (primary): H = 3 months, >= 2 insiders, >= $100k.
- V2: H = 1.  V3: H = 6.  V4: single-insider purchases >= $100k (non-cluster), H = 3.

## Costs
Long-only excess vs benchmark; cost 30 bps per side on names entering/leaving (small caps), charged on
portfolio turnover. Implementation would hedge with a small-cap index (IWM), not modelled.

## Rejection criteria (any one rejects H014)
1. V1 mean monthly net excess return NW t < 2.0.
2. 2013-2022 mean net excess <= 0 or t < 1.0.
3. Fewer than 15 names held on average (not diversifiable).
4. Break-even cost < 50 bps per side.
5. Excess concentrated in the bottom 2 dollar-volume deciles only (top-8 deciles mean excess t < 1).

## Planned robustness follow-up if it passes
Daily event study with EODHD daily prices (entry day after filing), IWM-hedged implementation, CEO/CFO-only
filter as a separately counted variant, then holdout.
