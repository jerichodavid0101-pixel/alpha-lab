# Forward tracking (paper only, no orders)

Rules tracked from signal date 2026-12-16 onward: V1.0 (baseline) and C1 (joint stress).
Run after each US close: `python3 EF-013/scripts/forward_track.py` (needs MASSIVE_API_KEY). It rewrites
FORWARD_LOG.csv with every signal and fills the next-session open→close outcome once it exists.

Pre-declared forward verdict for C1 (FORWARD VALIDATED requires all): >= 30 forward trades, mean net (10 bp) > 0
with 90% CI lower bound > 0, and mean > the mean of SPY<=−1% days without relative weakness over the same window.
At ~5 signals a year (more in crises) that takes years; treat it as a crisis-only playbook, not an income strategy.
V1.0 is tracked only to document the decay; it is not a candidate.
