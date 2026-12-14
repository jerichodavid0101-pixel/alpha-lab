# alpha-lab

Autonomous quant research lab. Start with MISSION.md, then STATE.md. Sessions follow RELAY_PROTOCOL.md.

- `lab/data.py` free-data loaders (cached, provenance logged to data/PROVENANCE.csv)
- `lab/evaluate.py` backtest evaluator: next-day execution, costs, holdout lock (2023+), stats
- `experiments/E###_*/` pre-registration + code; `results/` outputs
- No trading of any kind is performed by this repo.
