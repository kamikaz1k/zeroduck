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

During implementation run [focused checks](workspace/README.md#choosing-checks)
for the changed behavior and its callers. Combine names to share prerequisites.
Before handing a completed change back for the next assignment, run
`.venv/bin/python -B workspace/check.py full --record` on the final inputs
and confirm `python3 workspace/check.py status`. Keep partial results and
failed attempts visible. The full suite runs offline.
