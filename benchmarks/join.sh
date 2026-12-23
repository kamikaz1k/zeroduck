#!/bin/bash
# Optional 'full' runs after public data and lineitem.py have populated .build/real.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .build
out=$(mktemp -d .build/join-run.XXXXXX)
echo "Results in $out"
.tools/zero pack --file engine/table-v14.hex --out .build/control-v14 --executable
.tools/zero pack --file engine/join.hex --out .build/join --executable
.venv/bin/python tests/check_join.py .build/control-v14 .build/join
.tools/zero pack --file engine/join-by.hex --out .build/join-by --executable
.venv/bin/python tests/check_join_by.py
.venv/bin/python tests/join_fixtures.py
.venv/bin/python tests/join_by.py
run() {
  docker run --rm --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges \
    --user 65534:65534 --platform linux/arm64 -v "$PWD/.build:/bench:ro" \
    -v "$PWD/benchmarks:/scripts:ro" -w /bench --tmpfs /tmp:rw,size=256m,mode=1777 \
    --memory=3g --pids-limit=128 rust:1.90-slim-bookworm bash "$@"
}
run /scripts/join_check.sh | tee "$out/checks.log"
run /scripts/join_by_check.sh | tee "$out/by-checks.log"
if [[ ${1:-} == scale ]]; then
  mkdir -p .build/real
  .venv/bin/python tests/join_scale.py >"$out/files.txt"
  .tools/zero pack --file benchmarks/sampler-join.hex --out .build/profile-join --executable
  run /scripts/join_trials.sh time scale >"$out/scale.csv" 2>"$out/scale.log"
  run /scripts/join_trials.sh time scale >"$out/repeat.csv" 2>"$out/repeat.log"
  run /scripts/join_trials.sh time grouped >"$out/grouped.csv" 2>"$out/grouped.log"
  for type in memory duck-memory; do
    run /scripts/join_trials.sh "$type" scale >"$out/$type.csv" 2>"$out/$type.log"
    run /scripts/join_trials.sh "$type" grouped >"$out/grouped-$type.csv" 2>"$out/grouped-$type.log"
  done
  run /scripts/join_profile.sh >"$out/profile.pc"
  .venv/bin/python benchmarks/join_scale_report.py "$out"
fi
if [[ ${1:-} == full ]]; then
  run /scripts/join_trials.sh >"$out/paired.csv" 2>"$out/paired.log"
  run /scripts/join_trials.sh memory >"$out/memory.csv" 2>"$out/memory.log"
  .venv/bin/python benchmarks/join_report.py "$out"
fi
if [[ ${1:-} == reduce ]]; then
  mkdir -p .build/real
  .venv/bin/python tests/join_scale.py >"$out/files.txt"
  .venv/bin/python tests/reduce_data.py >"$out/extra.txt"
  for control in key-merge key-merge-by shared-by; do
    .tools/zero pack --file "experiments/$control.hex" --out ".build/$control" --executable
  done
  .tools/zero pack --file benchmarks/sampler-join.hex --out .build/profile-join --executable
  .venv/bin/python - <<'PY'
from pathlib import Path
reader,profile=[Path('.build/'+p).read_bytes() for p in ('join','profile-join')]
assert profile[124:len(reader)]==reader[124:] and len(profile)==len(reader)+120
PY
  run /scripts/join_profile.sh >"$out/profile.pc"
  for job in old-memory memory duck-memory; do
    run /scripts/join_trials.sh "$job" reduce >"$out/$job.csv" 2>"$out/$job.log"
  done
  for suite in reduce controls shared; do
    for trial in first repeat; do
      run /scripts/join_trials.sh time "$suite" >"$out/$suite-$trial.csv" 2>"$out/$suite-$trial.log"
    done
    echo "$suite (shared compares the default grouped reader with the experimental mapping)"
    .venv/bin/python benchmarks/reduce_report.py "$out/$suite-first.csv" "$out/$suite-repeat.csv"
  done
fi
if [[ ${1:-} == reduce-public ]]; then
  .tools/zero pack --file experiments/key-merge.hex --out .build/key-merge --executable
  run /scripts/join_trials.sh time public >"$out/public.csv" 2>"$out/public.log"
  run /scripts/join_trials.sh time public >"$out/public-repeat.csv" 2>"$out/public-repeat.log"
  .venv/bin/python benchmarks/reduce_report.py "$out/public.csv" "$out/public-repeat.csv"
fi
if [[ ${1:-} == probe ]]; then
  mkdir -p .build/real
  .venv/bin/python tests/join_scale.py >"$out/files.txt"
  .venv/bin/python tests/reduce_data.py >"$out/extra.txt"
  .venv/bin/python tests/probe_data.py >"$out/sparse.txt"
  for f in reduced reduced-by; do
    .tools/zero pack --file experiments/$f.hex --out .build/$f --executable
  done
  for f in reduced join; do
    .tools/zero pack --file benchmarks/build-$f.hex --out .build/build-$f-scalar --executable
    .tools/zero pack --file benchmarks/build-$f-by.hex --out .build/build-$f-grouped --executable
  done
  .tools/zero pack --file benchmarks/sampler-worker-before.hex --out .build/worker --executable
  .tools/zero pack --file benchmarks/sampler-worker.hex --out .build/worker-after --executable
  .tools/zero pack --file benchmarks/sampler-join.hex --out .build/profile-join --executable
  for f in nohint-join nohint-join-by; do
    .tools/zero pack --file experiments/$f.hex --out .build/$f --executable
  done
  .venv/bin/python tests/check_probe.py
  run /scripts/probe_trials.sh >"$out/build.csv"
  run /scripts/probe_workers.sh worker >"$out/before.pc"
  run /scripts/probe_workers.sh worker-after >"$out/after.pc"
  run /scripts/join_profile.sh >"$out/parent.pc"
  for suite in reduce sparse controls hint; do
    run /scripts/probe_compare.sh time "$suite" >"$out/$suite.csv" 2>"$out/$suite.log"
    .venv/bin/python benchmarks/reduce_report.py "$out/$suite.csv"
  done
  for job in old-memory memory; do
    run /scripts/probe_compare.sh "$job" controls >"$out/$job.csv" 2>"$out/$job.log"
  done
  .venv/bin/python benchmarks/probe_report.py "$out"
fi
if [[ ${1:-} == selective || ${1:-} == strings ]]; then
  for f in eager eager-by; do
    .tools/zero pack --file experiments/$f.hex --out .build/$f --executable
  done
  if [[ $1 == selective ]]; then
    mkdir -p .build/real
    .venv/bin/python tests/join_scale.py >"$out/files.txt"
    for f in join join-by; do
      .tools/zero pack --file benchmarks/mark-$f.hex --out .build/mark-$f --executable
    done
    .venv/bin/python tests/check_hint.py
    run /scripts/check_hint.sh | tee "$out/hint.log"
    for job in time memory old-memory; do
      run /scripts/selective_trials.sh "$job" selectivity >"$out/$job.csv" 2>"$out/$job.log"
    done
    .venv/bin/python benchmarks/reduce_report.py "$out/time.csv"
    run /scripts/selective_trials.sh time reduce >"$out/full.csv" 2>"$out/full.log"
    .venv/bin/python benchmarks/reduce_report.py "$out/full.csv"
  else
    for suite in strings strings8; do
      run /scripts/join_trials.sh time "$suite" >"$out/$suite.csv" 2>"$out/$suite.log"
      .venv/bin/python benchmarks/string_report.py "$out/$suite.csv"
    done
  fi
fi
