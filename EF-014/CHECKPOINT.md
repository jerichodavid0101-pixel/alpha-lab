# EF-014 checkpoint
- 2026-12-16 12:50 UTC: data fetched (Massive grouped daily 2016-12-19..2026-12-15, 10,799 CS/ADRC tickers; short interest 4.0M rows; dividends 1.83M; splits 14k). Hashes in data/manifest.json.
- 2026-12-16 13:00 UTC: protocol + 50 hypotheses committed before outcomes (commit "pre-register").
- S01 DEV screen: 3/50 pass BH FDR 10% (H35, H43, H04). One implementation bug fixed during the run (pandas `.between` on a DataFrame in H17; same condition, rewritten as >= and <=).
- S02 VAL: H43 and H35 pass Holm; H04 reverses.
- S03 HOLD (single look): H43 passes (+4.06%/trade net excess, t 2.0); H35 fails (-1.29%). HOLD now exposed.
- Status: 1 VALIDATED HISTORICALLY, 11 INCONCLUSIVE (forward tracked), 38 RETIRED.
- 2026-12-16 13:07 UTC: first forward run for the 2026-12-15 close (before the 12-16 open): 3 signals (H31 CYPH short, H50 BWFG/FRAF long).
- Next: scheduled daily run after the close (America/Toronto), see REFINEMENT_PROTOCOL.md.
- 2026-12-16 daily run (Toronto 19:08): 9 signals (H05 NWGL, H27 VLTO, H50 x7). Fixed runner: removed slow sequential reference download from fetch_panel.py (fetch_ref.py does it in parallel) and an empty-log dedup bug. No forward trades scored yet; no refinements.
