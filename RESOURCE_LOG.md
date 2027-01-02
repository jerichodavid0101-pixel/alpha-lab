# Resource log

| utc | session | work | data fetched | notes |
|---|---|---|---|---|
| 2026-12-14T23:30Z | bootstrap | repo + toolkit + E001 | Yahoo ETFs | network allowlist extended (approved by Jericho) |
| 2026-12-15T00:10Z | shift | E002 turn-of-month (rejected) | Yahoo SPY IWM EFA EWJ QQQ ^GSPC | ok |
| 2026-12-15T01:10Z | shift | E003 VIX term structure (rejected) | Yahoo ^VIX ^VIX3M SPY | ok |
| 2026-12-15T02:10Z | shift | E004 funding carry (candidate), E005 prereg | Binance spot/perp/funding BTC ETH 2020-22 | api.binance.com geo-blocked; data.binance.vision fine |
| 2026-12-15T03:10Z | shift | E005 robustness + S001 holdout look | Binance 15 coins 2020-22; BTC/ETH 2023-26 (holdout); Yahoo BTC=F; FRED DTB3 | download of 15 coins took ~15 min |
| 2026-12-15T04:10Z | shift | E006 Treasury month-end (candidate), E007 prereg | Yahoo TLT IEF SHY VUSTX | ok |
| 2026-12-15T05:10Z | shift | E007 robustness + S002 holdout look | Yahoo ZN=F ZB=F LQD TIP GOVT AGG TLT SHY | EODHD contracts not tried |
| 2026-12-15T06:10Z | shift | panel build + E008 reversal (rejected) | EODHD bulk 276 month-ends (~27.7k API calls), symbol lists | panel 21MB committed |
| 2026-12-15T07:10Z | shift | E009 insider clusters (rejected) | SEC insider datasets 68 quarters (~1GB) | ok |
| 2026-12-15T08:10Z | shift | E010 insider liquid daily events (rejected) | EODHD daily ~4.8k tickers (~4.8k calls) | ok |
| 2026-12-15T09:10Z | shift | E011 intraday momentum (rejected) | Massive minute SPY QQQ IWM 2017-22 (216 calls) | ok |
| 2026-12-15T09:33Z | shift | E012 PEAD (rejected) | SEC submissions ~4.5k requests; EODHD daily (mostly cached) | long data fetch |
| 2026-12-15T10:10Z | shift | E013 xs funding carry (rejected) | Binance (cached) | leverage bug fixed before evaluation |
| 2026-12-15T11:10Z | shift | E014 Russell recon (rejected, borderline) | Yahoo ^RUT ^GSPC | ok |
| 2026-12-15T12:10Z | shift | E015 vol-managed (rejected) | Yahoo 6 ETFs | ok |
| 2026-12-15T13:10Z | shift | E016 overnight (rejected) | Yahoo SPY QQQ IWM EFA | ok |
| 2026-12-15T14:10Z | shift | E017 credit lead (rejected) | FRED BAA10Y DBAA DAAA, Yahoo SPY HYG | ok |
| 2026-12-15T15:10Z | shift | E018 ex-dividend (rejected), H038 spun off | Yahoo 7 ETFs | one HTTP 429; added query2 fallback |
| 2026-12-15T16:10Z | shift | E019 post-ex replication (rejected) | Yahoo 14 ETFs, EODHD div for 2 | Yahoo events endpoint 429 -> used EODHD |
| 2026-12-15T17:10Z | shift | E020 sector BAB (candidate), E021 prereg | Yahoo 9 SPDRs + SPY, FRED DTB3 | ok |
| 2026-12-15T18:10Z | shift | E021 BAB robustness (rejected: duration) | Yahoo SPDR + Vanguard sectors, SPY VTI TLT, FRED DTB3 | ok |
| 2026-12-15T19:10Z | shift | E022 quarter-end (rejected), H039 spun off | Yahoo 9 SPDRs + SPY, EODHD monthly panel (local) | ok |
| 2026-12-15T20:10Z | shift | E023 quarter-start reversal (rejected), H040 queued | EODHD monthly panel (local) | ok |
| 2026-12-15T21:10Z | shift | E024 real-yield gold (rejected); H011 blocked | FRED DFII10 DTB3, Yahoo GLD GC=F | treasurydirect/fiscaldata hosts blocked |
| 2026-12-15T22:10Z | shift | E025 copper/gold -> yields (rejected) | Yahoo HG=F GC=F IEF ZN=F, FRED DGS10 DTB3 | ok |
| 2026-12-15T23:10Z | shift | Full FINAL_REPORT.md written | none | ok |
| 2026-12-16T00:10Z | shift | E026 TSMOM (candidate), E027 prereg | Yahoo 8 ETFs, FRED DTB3 | ok |
| 2026-12-16T01:10Z | shift | E027 TSMOM robustness (not frozen: DSR) | Yahoo 10 futures + 8 ETFs, FRED DTB3 | ok |
| 2026-12-16T02:10Z | shift | E028 commodity roll (rejected) | Yahoo USO USL UNG UNL | ok |
| 2026-12-16T03:10Z | shift | E029 crypto weekend (rejected) | Binance spot daily BTC ETH | ok |
| 2026-12-16T04:10Z | shift | E030 jobs day (rejected); Yahoo cache bug fix + audit of 21 experiments | Yahoo (full refetch), local panels | E005 audit rerun stopped (Binance refetch slow) |
| 2026-12-16T05:10Z | shift | E031 small-cap reversal (rejected) | EODHD monthly panel (local) | ok |
| 2026-12-16T06:10Z | shift | E032 month-end rebalancing fresh markets (candidate), E033 prereg | Yahoo XIU.TO XBB.TO ISF.L IGLT.L EFA BWX VTI BND | ok |
| 2026-12-16T06:20Z | shift | E033 rebalancing robustness (not frozen: cost) | Yahoo (cached) | ok |
| 2026-12-16T07:10Z | shift | E034 mid-month coupon (rejected) | Yahoo TLT IEF VUSTX ZN=F | ok |
| 2026-12-16T08:10Z | shift | E035 crypto pre-funding hour (rejected) | Binance spot 1h + funding BTC ETH 2020-22 | ok |
| 2026-12-16T09:10Z | shift | E036 OPEX week (rejected) | Yahoo SPY QQQ IWM, FRED DTB3 | ok |
| 2026-12-16T10:10Z | shift | E037 pre-holiday (rejected) | Yahoo SPY IWM ^GSPC | ok |
| 2026-12-16T11:10Z | shift | E038 sector weekly reversal (rejected) | Yahoo SPDR + Vanguard sectors | ok |
| 2026-12-16T12:10Z | shift | E039 momentum seasonality (rejected); H025 blocked | EODHD monthly panel (local) | ok |
| 2026-12-16T13:10Z | shift | H042-H050 registered; E040 VIX roll (rejected) | Yahoo VIXY SPY, FRED VIXCLS VXVCLS DTB3 | ok |
| 2026-12-16T14:10Z | shift | E041 FX carry (rejected) | Yahoo FXA FXB FXC FXE FXF FXY SPY, FRED OECD 3m rates + DTB3 | ok |
| 2026-12-16T15:10Z | shift | E042 leveraged-ETF decay (rejected) | Yahoo SSO SDS QLD QID SPY | ok |
| 2026-12-16T16:10Z | shift | E043 close reversal (rejected) | Massive minute points (cached), Yahoo div factors | ok |
| 2026-12-16T17:10Z | shift | E044 GDX/GLD (rejected) | Yahoo GDX GLD SPY | ok |
| 2026-12-16T18:10Z | shift (long) | E045 5.02 8-Ks (rejected); SEC 8-K refetch x2 (~75 min, first killed at 30-min limit) | data.sec.gov submissions 3,679 CIKs; EODHD EOD 1,936 tickers | background limit; made resumable |
| 2026-12-16T19:10Z | shift | E046 insider selling (rejected); rebuilt SEC insider sales 2006-2022 (~20 min, resumable) | www.sec.gov DERA insider zips x68, EODHD monthly panel | ok |
| 2026-12-16T20:10Z | shift | E047 CME gap (rejected) | Binance spot 1h BTCUSDT 2017-12..2022-12 | ok |
| 2026-12-16T21:10Z | shift | Registered H051-H058; E048 tax-loss January (rejected) | EODHD monthly panel (local) | ok |
| 2026-12-17T01:47Z | daily run | Daily summary posted; E049 52-week high (rejected) | EODHD monthly panel (local) | ok |
| 2026-12-20T01:47Z | daily run | Summary posted (Dec 18-19 runs lost to an API error); E050 dividend initiations (rejected) | cached EODHD daily, Yahoo SPY | ok |
| 2026-12-21T01:47Z | daily run | Summary posted; E051 release timing (rejected), H059 registered | cached EODHD daily, SEC 8-K panel, Yahoo SPY | ok |
| 2026-12-22T01:47Z | daily run | Summary posted; E052 pre-market reversal (rejected) | EODHD daily ~1,000 new tickers, SEC 8-K panel, Yahoo SPY | ok |
| 2026-12-23T01:47Z | daily run | Summary posted; E053 Binance listings (rejected) | data.binance.vision S3 index (2,045 symbols), spot 1d klines for 235 listings; api.binance.com is HTTP 451 | ok |
| 2026-12-24T01:47Z | daily run | Summary posted; E054 net issuance (rejected) | SEC XBRL frames API x51 (data.sec.gov), EODHD monthly panel | ok |
| 2026-12-25T01:47Z | daily run | Summary posted; registered H060-H064; E055 asset growth (rejected) | SEC XBRL frames us-gaap:Assets x51, EODHD monthly panel | ok |
| 2026-12-26T01:47Z | daily run | Summary posted; E056 accruals (rejected) | SEC XBRL annual frames NI + CFO x13 each, cached Assets frames, EODHD monthly panel | ok |
| 2026-12-27T01:47Z | daily run | Summary posted; E057 gross profitability (rejected) | SEC XBRL annual frames (GrossProfit, 3 revenue tags, 2 cost tags), cached Assets, EODHD monthly | ok |
| 2026-12-28T01:47Z | daily run | Summary posted; E058 cash-flow yield (rejected) | cached SEC frames (CFO, dei shares), EODHD monthly | ok |
| 2026-12-29T01:47Z | daily run | Summary posted; E059 quality composite (rejected) | cached SEC frames, EODHD monthly | ok |
| 2026-12-30T01:47Z | daily run | Summary posted; registered H065-H069; E060 country momentum (rejected) | Yahoo 20 iShares country ETFs | ok |
| 2026-12-31T01:47Z | daily run | Summary posted; E061 crypto XS momentum (rejected); ~9k Binance monthly zips (~10 min, background) | data.binance.vision spot 1d, 347 USDT pairs | ok |
| 2027-01-01T01:47Z | daily run | Summary posted; E062 curve-slope duration timing (rejected) | FRED T10Y2Y DTB3, Yahoo VUSTX VFITX TLT | ok |
| 2027-01-02T01:47Z | daily run | Summary posted; E063 weekly large-cap reversal (rejected) | cached EODHD daily (3,216 tickers), EODHD monthly panel, Yahoo SPY calendar | ok |
