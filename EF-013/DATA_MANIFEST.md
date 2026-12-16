# EF-013 data manifest

Raw vendor files sit in `EF-013/data/raw/` (gitignored: vendor terms, size). Rebuild with:
`python3 EF-013/scripts/fetch_data.py && python3 EF-013/scripts/fetch_massive.py day && python3 EF-013/scripts/fetch_massive.py min IWM SPY && python3 EF-013/scripts/divs.py && python3 EF-013/scripts/features.py`
Hashes below identify the exact files used for every result in this branch (fetched 2026-12-16 UTC).
Yahoo rows end 2026-12-14 (Yahoo had not yet published 2026-12-15 at fetch time); Massive ends 2026-12-15.

| Dataset | Source | Rows | First | Last | sha256 (first 16) |
|---|---|---|---|---|---|
| yahoo_IWM | yahoo chart v8 | 6677 | 2000-05-26 | 2026-12-14 | b47e2fffba5a7bd8 |
| yahoo_SPY | yahoo chart v8 | 8527 | 1993-01-29 | 2026-12-14 | 42ac50ee904b7c9c |
| yahoo_VTWO | yahoo chart v8 | 4082 | 2010-09-22 | 2026-12-14 | 8999aac4ce0a82a6 |
| yahoo_IJR | yahoo chart v8 | 6677 | 2000-05-26 | 2026-12-14 | 78b59483bb46e915 |
| yahoo_VB | yahoo chart v8 | 5755 | 2004-01-30 | 2026-12-14 | 3e689c195d6ffbec |
| yahoo_SCHA | yahoo chart v8 | 4304 | 2009-11-03 | 2026-12-14 | 3a409145cfd881d9 |
| yahoo_MDY | yahoo chart v8 | 7956 | 1995-05-04 | 2026-12-14 | 96619ee45ef77a86 |
| yahoo_IWN | yahoo chart v8 | 6634 | 2000-07-28 | 2026-12-14 | 58d4a2fbcdb6ef5c |
| yahoo_IWO | yahoo chart v8 | 6634 | 2000-07-28 | 2026-12-14 | a000121e981bab3e |
| yahoo_TNA | yahoo chart v8 | 4544 | 2008-11-19 | 2026-12-14 | f9103a70105c1115 |
| yahoo_URTY | yahoo chart v8 | 4236 | 2010-02-11 | 2026-12-14 | f2a45be669a0bb97 |
| yahoo_QQQ | yahoo chart v8 | 6985 | 1999-03-10 | 2026-12-14 | eba1734643bcf172 |
| yahoo_DIA | yahoo chart v8 | 7271 | 1998-01-20 | 2026-12-14 | 0a3b157d1cf10da5 |
| yahoo_IVV | yahoo chart v8 | 6682 | 2000-05-19 | 2026-12-14 | a07d303bffd5ea04 |
| yahoo_IDX_RUT | yahoo chart v8 | 9306 | 1990-01-02 | 2026-12-14 | cd7f8cc1eedf0edb |
| yahoo_IDX_GSPC | yahoo chart v8 | 9306 | 1990-01-02 | 2026-12-14 | f591bf46cdcf41ad |
| yahoo_IDX_VIX | yahoo chart v8 | 9310 | 1990-01-02 | 2026-12-16 | c994e4b6d30b4261 |
| yahoo_IDX_VIX3M | yahoo chart v8 | 5136 | 2006-07-17 | 2026-12-14 | 504268442ed3d207 |
| yahoo_RTY_F | yahoo chart v8 | 2377 | 2017-07-10 | 2026-12-16 | 097469d538cc3c54 |
| yahoo_ES_F | yahoo chart v8 | 6627 | 2000-09-18 | 2026-12-16 | 3e56c9544cdb5a26 |
| yahoo_HYG | yahoo chart v8 | 4952 | 2007-04-11 | 2026-12-14 | 8f1a914d834ea651 |
| yahoo_LQD | yahoo chart v8 | 6134 | 2002-07-30 | 2026-12-14 | e6c6af79993c9a9b |
| yahoo_TLT | yahoo chart v8 | 6134 | 2002-07-30 | 2026-12-14 | 343572d04a1163af |
| yahoo_IEF | yahoo chart v8 | 6134 | 2002-07-30 | 2026-12-14 | 29b39f1f98ff5d09 |
| yahoo_UUP | yahoo chart v8 | 4980 | 2007-03-01 | 2026-12-14 | 210e4b12466ddfff |
| yahoo_RSP | yahoo chart v8 | 5944 | 2003-05-01 | 2026-12-14 | 0c84623f4598b322 |
| yahoo_XLF | yahoo chart v8 | 7037 | 1998-12-22 | 2026-12-14 | c7491f7e674c38ef |
| yahoo_KRE | yahoo chart v8 | 5152 | 2006-06-22 | 2026-12-14 | 1c1724c1f9bbd7f2 |
| fred_DGS10 | FRED fredgraph csv | 16945 | 1962-01-02 | 2026-12-14 | 55209b6ecf1de00d |
| fred_DGS2 | FRED fredgraph csv | 13185 | 1976-06-01 | 2026-12-14 | 90dfde8f1182b007 |
| fred_DGS3MO | FRED fredgraph csv | 11815 | 1981-09-01 | 2026-12-14 | 545ed0931cbdf952 |
| fred_BAMLH0A0HYM2 | FRED fredgraph csv | 792 | 2023-12-18 | 2026-12-14 | 85644ac524e96cb3 |
| fred_BAMLC0A0CM | FRED fredgraph csv | 792 | 2023-12-18 | 2026-12-14 | 9376b60346760092 |
| fred_DTWEXBGS | FRED fredgraph csv | 5465 | 2006-01-02 | 2026-12-11 | f8b5dd87159f02f2 |
| fred_VIXCLS | FRED fredgraph csv | 9640 | 1990-01-02 | 2026-12-14 | 5333354fc2c10d29 |
| fred_T10Y2Y | FRED fredgraph csv | 13186 | 1976-06-01 | 2026-12-15 | 5dec683d31929813 |
| fred_NFCI | FRED fredgraph csv | 2918 | 1971-01-08 | 2026-12-04 | d0e08b52b66c8bf9 |
| massive_day_IWM_adj | Massive (Polygon) REST | 2511 | 2016-12-19 | 2026-12-15 | 67903609d8bb09b5 |
| massive_day_IWM_raw | Massive (Polygon) REST | 2511 | 2016-12-19 | 2026-12-15 | 67903609d8bb09b5 |
| massive_day_SPY_adj | Massive (Polygon) REST | 2511 | 2016-12-19 | 2026-12-15 | 292cf78be562e96c |
| massive_day_SPY_raw | Massive (Polygon) REST | 2511 | 2016-12-19 | 2026-12-15 | 292cf78be562e96c |
| massive_div_IJR | Massive (Polygon) REST | 80 | - | - | df9ef64f586965ea |
| massive_div_IWM | Massive (Polygon) REST | 80 | - | - | b7a280852b86d0ba |
| massive_div_MDY | Massive (Polygon) REST | 80 | - | - | 3a2e2153850b3538 |
| massive_div_SCHA | Massive (Polygon) REST | 70 | - | - | f3ffa56883a23694 |
| massive_div_SPY | Massive (Polygon) REST | 94 | - | - | 1aed5cd15e02dc17 |
| massive_div_VB | Massive (Polygon) REST | 62 | - | - | d52a79dafa469d0d |
| massive_div_VTWO | Massive (Polygon) REST | 50 | - | - | 55ed6c789a51fd7b |
| massive_min_IWM | Massive (Polygon) REST | 975589 | 2016-12-19 | 2026-12-15 | a0b3c9ecfd82a989 |
| massive_min_SPY | Massive (Polygon) REST | 975634 | 2016-12-19 | 2026-12-15 | 7c15984dd8b07442 |

## Sources tried and status
| Source | Status |
|---|---|
| Yahoo chart API | OK. Primary daily OHLCV 2000-05-26+ (split-adjusted OHLC, separate dividend-adjusted close) |
| Massive (Polygon) | OK. Daily raw + adjusted 2016-12-19+, 1-minute regular session 2016-12+ (plan blocks earlier dates: HTTP 403), dividends/splits reference |
| EODHD | BLOCKED: HTTP 401 Unauthenticated for every call (key in environment rejected). Could have given a second pre-2017 source |
| Stooq | BLOCKED: empty response from this network |
| FRED | OK for yields, VIX, dollar, NFCI. ICE BofA credit spreads only return the last 3 years (licensing), so HYG/IEF and LQD/IEF ETF ratios proxy credit |
| Unusual Whales (original report's source) | Not available; original report not provided |
| Options positioning (GEX, OI), ETF creations/redemptions, short interest, closing-auction imbalance feeds | BLOCKED: no free point-in-time source on this network (cboe.com/nasdaq.com/federalreserve.gov not allowlisted; iShares site reachable but only current holdings/flows, not daily history) |
| FOMC / CPI release calendars | BLOCKED (federalreserve.gov, bls.gov not allowlisted). NFP approximated by first-Friday rule; OpEx by third-Friday rule; Russell recon by last-Friday-of-June rule |
