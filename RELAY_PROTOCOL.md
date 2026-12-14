# Relay protocol (read fully at the start of every session)

Each hourly session is a fresh container. Everything that matters lives in this repo on branch
`claude/project-thread-gx7ejv` (the **lab branch**). Never rely on memory of previous sessions.

## Start (≤5 min)
1. `git fetch origin claude/project-thread-gx7ejv && git checkout claude/project-thread-gx7ejv && git pull`
2. `pip install -q -r requirements.txt`
3. Read MISSION.md, STATE.md (fully), the tail of EXPERIMENTS.csv, REJECTED.md headings, SURVIVORS.md.
4. Check the **lease** in STATE.md. If another session's lease is < 55 minutes old, do not run an
   experiment: append a line to RESOURCE_LOG.md ("skipped, lease held") and stop.
5. Take the lease: set `lease:` in STATE.md to the current UTC time + your session marker, commit, push.

## Work (aim for one complete experiment, ≤40 min of wall time)
1. Pick the experiment named in STATE.md "Next up". If it is blocked, pick the highest-priority
   `queued` hypothesis in HYPOTHESES.csv that is not blocked.
2. Create `experiments/E###_<slug>/prereg.md` (copy experiments/PREREG_TEMPLATE.md) and **commit it
   before writing results**. Variants must be listed up front; n_variants counts toward multiple testing.
3. Write `experiments/E###_<slug>/run.py` using `lab.data` and `lab.evaluate`. Never pass
   `holdout=True` unless executing a planned holdout look for a frozen survivor.
4. Run it; save `results/E###.md` (human summary) and `results/E###.json` (stats).
5. Apply the pre-registered rejection criteria literally. Then:
   - Rejected → add a section to REJECTED.md (what, numbers, why) and set hypothesis status `rejected`.
   - Promising → status `candidate`; queue at most ONE pre-registered robustness follow-up (other assets,
     sub-periods, cost stress). No new filters invented after seeing results unless registered as a new
     hypothesis with its own id and counted as extra trials.
   - Passed robustness → freeze rules in SURVIVORS.md as `[S###] ...`, then (and only then) one holdout look.
6. Append a row to EXPERIMENTS.csv; update HYPOTHESES.csv status; add new hypotheses suggested by
   findings (new ids, with mechanism).

## Finish (≤5 min)
1. Update STATE.md: what was done, key numbers, "Next up" (with reason by expected information gain),
   open blockers, and clear the lease.
2. Append to RESOURCE_LOG.md: session time, experiments run, data fetched, any failures.
3. Regenerate FINAL_REPORT.md sections that changed (it should always be a current best report).
4. `git add -A && git commit -m "E###: <one line>" && git push origin claude/project-thread-gx7ejv`
   (retry on network errors; if rejected, `git pull --no-rebase` then push).

## Blockers
If a data source fails: try the alternate listed in DATA_SOURCES.md once, then log under "Blockers" in
STATE.md and move on. Never pay for anything, never add credentials, never place orders.

## Campaign end
When ≥ 30 hypotheses have been resolved or no queued hypothesis is worth testing, write the full
FINAL_REPORT.md, set STATE.md `phase: complete`, and propose the next campaign there.
