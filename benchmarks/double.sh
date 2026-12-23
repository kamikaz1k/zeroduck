#!/bin/bash
# Requires the Linux DuckDB CLI, ClickBench hits and NYC yellow files in .build.
set -euo pipefail
cd "$(dirname "$0")/.."
out=${OUT:-$(mktemp -d .build/double.XXXXXX)}
echo "Writing to $out"
tests/layout.sh
run() {
  local name=$1 job=$2 suite=$3
  shift 3
  docker run --rm --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges \
    --user 65534:65534 --platform linux/arm64 -v "$PWD/.build:/bench:ro" -v "$PWD/benchmarks:/scripts:ro" \
    -w /bench --tmpfs /tmp:rw,size=256m,mode=1777 --memory=3g --pids-limit=128 \
    rust:1.90-slim-bookworm env "$@" bash /scripts/join_trials.sh "$job" "columns$suite" >"$out/$name.csv" 2>"$out/$name.log"
  if [[ $job == time ]]; then .venv/bin/python benchmarks/measure_summary.py "$out/$name.csv"; else cat "$out/$name.csv"; fi
}
case ${1:-all} in
  all|taxi)
    .tools/zero pack --file experiments/double-eager.hex --out .build/double-eager --executable >/dev/null
    run mask time Double COMPARE_READER=double-eager ;;
  groups) ;;
  *) echo "Expected all, taxi or groups" >&2; exit 2 ;;
esac
if [[ ${1:-all} != taxi ]]; then
  for passes in 1 2 4; do
    run "q$passes" time DistinctGroupsBounded PASSES="$passes"
    run "mem$passes" memory DistinctGroupsBounded PASSES="$passes"
  done
  run duck duck-memory DistinctGroupsBounded
fi
if [[ ${1:-all} == all ]]; then
  for task in capacity spill large oracle; do
    suffix=csv
    scratch=(--mount type=volume,destination=/tmp)
    if [[ $task == capacity ]]; then
      suffix=log
      scratch=(--tmpfs /tmp:rw,size=256m,mode=1777)
    fi
    docker run --rm --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges \
      --user 65534:65534 --platform linux/arm64 -v "$PWD/.build:/bench:ro" -v "$PWD/benchmarks:/scripts:ro" \
      -w /bench "${scratch[@]}" --memory=3g --pids-limit=128 rust:1.90-slim-bookworm \
      bash "/scripts/double_$task.sh" >"$out/$task.$suffix" 2>"$out/$task.stderr"
    cat "$out/$task.$suffix"
  done
  docker run --rm --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges \
    --user 65534:65534 --platform linux/arm64 -v "$PWD/.build:/bench:ro" -v "$PWD/benchmarks:/scripts:ro" \
    -w /bench --tmpfs /tmp:rw,size=256m,mode=1777 --memory=1g --pids-limit=128 \
    rust:1.90-slim-bookworm bash /scripts/apache.sh >"$out/apache.tsv"
  .venv/bin/python tests/check_apache.py "$out/apache.tsv"
fi
