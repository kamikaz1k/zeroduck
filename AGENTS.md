# Working on ZeroDuck

[Start in the workspace](workspace/README.md) for the reader map, toolchain,
resource limits, tests, known failures and proof boundaries.
`python3 workspace/check.py status` compares this checkout with the last
recorded run. `python3 workspace/check.py list` shows the runnable checks.

[ROADMAP.json](ROADMAP.json) supplies the dashboard's priorities, acceptance
checks and decisions. [PLAN.md](PLAN.md) is the experiment history.
Use the same task IDs when work moves between them. State the reader,
dataset and physical or modeled scale when reporting evidence.

The normal packer and the proof tools have separate pins. The workspace
runner keeps raw evidence under `.build/workspace/` and compares fresh
receipts with [reviewed results](benchmarks/results). The end-to-end SQL
proof remains open even when the diagnostic checks pass.
