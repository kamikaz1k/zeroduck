#!/bin/bash
# Reproduce the fixed 14-query suite, or the eight original-file cold controls.
set -euo pipefail
cd "$(dirname "$0")/../.."
g=benchmarks/vm/guests.sh
mode=${1:-apple}
compare=${COMPARE:-0}
reader=${READER:-release}
cold=0
case $mode in
  apple) runner=apple; rounds=10 ;;
  expanded) runner=apple; rounds=6 ;;
  apple-host) runner=apple; rounds=4 ;;
  cold) runner=apple; rounds=4; cold=1 ;;
  docker) runner=control; rounds=4 ;;
  *) echo 'Usage: bash benchmarks/vm/goal.sh [apple|expanded|cold|apple-host|docker]' >&2; exit 2 ;;
esac
[[ $reader == release || $reader =~ ^v[0-9]+$ && $reader != v32 ]]
case $compare in
  0) width=2; baseline=$reader; flags=(--direct) ;;
  1) width=3; baseline=v32; flags=(--base v32); rounds=6 ;;
  *) exit 2 ;;
esac
rounds=${ROUNDS:-$rounds}
[[ $rounds =~ ^[1-9][0-9]*$ ]] && ((rounds%width==0)) || {
  echo "Expected a positive multiple of $width rounds in each order" >&2; exit 2; }
if ((cold)); then
  cases='adcount adgroups original37 original38 users100 phrases100 top100 google100'
  flags+=(--cold --controls)
elif [[ $mode == expanded ]]; then
  cases=$(.venv/bin/python -c 'from benchmarks.vm.goal_report import EXPANDED; print(*EXPANDED)')
  flags+=(--expanded)
else
  cases=$(.venv/bin/python -c 'from benchmarks.vm.goal_report import SUITE; print(*SUITE)')
fi
reverse=''
for case_name in $cases; do reverse="$case_name${reverse:+ $reverse}"; done
out=$(mktemp -d ".build/goal-$mode.XXXXXX")
echo "$out"
bash tests/layout.sh >"$out/layout.log"
cp .build/monotonic .build/v32 .build/runtime-bin/
if [[ $reader == release ]]; then
  cp .build/table .build/runtime-bin/release
else
  cmp .build/table ".build/runtime-bin/$reader"
fi
if [[ $runner == control ]]; then
  "$g" docker >"$out/container"
  trap 'docker stop -t 2 "$(cat "$out/container")" >/dev/null || true' EXIT
  # Only small projections go on Docker's temporary volume. Keep the original
  # shards on the read-only host mount. Do not mix these times with guest ext4.
  "$g" control bash -ec '
    mkdir -p /tmp/parquet/taxi
    cd /tmp/parquet
    cp /binset/duckdb .
    cp /host/taxi/*.parquet taxi/
    grep "  taxi/" /inputs/files.sha256 | sha256sum -c --quiet
    df -hT . /host/hits
    ./duckdb --version' >"$out/environment.log"
else
  "$g" apple bash -ec 'cmp ./duckdb /binset/duckdb; df -hT .; ./duckdb --version' >"$out/environment.log"
fi
if ((!cold)); then bash benchmarks/vm/holdout.sh "$runner" "$out"; fi
host=0
if [[ $mode == apple-host || $mode == docker ]]; then host=1; fi
shasum -a 256 benchmarks/vm/{scan_cases,scan_trials,clock}.sh benchmarks/runtime_cases.sh >"$out/drivers.sha256"
for order in a b; do
  if [[ $order == b ]]; then cases=$reverse; fi
  # Read the complete loop before any warmup. Refuse driver changes
  # between panels, even if every result happened to be identical.
  command=(bash -ec 'source /scripts/vm/scan_trials.sh' goal "$runner")
  if ((compare)); then command+=("$reader"); fi
  .venv/bin/python benchmarks/vm/host_trace.py "$out/host-load.csv" "$order" \
    "$g" "$runner" env BASELINE="$baseline" CASES="$cases" ROUNDS="$rounds" \
    RESOURCES=1 HOST_HITS="$host" DROP_INPUTS="$cold" "${command[@]}" >"$out/$order.csv" 2>"$out/$order.log" || {
      tail -8 "$out/$order.log" >&2; exit 1; }
  shasum -a 256 -c "$out/drivers.sha256" >"$out/$order-check.log"
  grep '^usage,' "$out/$order.log" | cut -c7- >"$out/$order-stats.csv"
done
.venv/bin/python benchmarks/vm/goal_report.py --monotonic "${flags[@]}" "$reader" \
  "$out"/{a,b}.csv >"$out/report.md"
if ((cold)); then
  .venv/bin/python benchmarks/vm/goal_io.py --cold --base "$baseline" "$out"/{a,b}.csv >"$out/io.md"
else
  .venv/bin/python benchmarks/vm/goal_io.py --base "$baseline" "$out"/{a,b}.csv >"$out/io.md"
fi
.venv/bin/python benchmarks/vm/goal_audit.py "$reader" --bindir .build/runtime-bin \
  --panel "$mode" "$out"/{a,b}.csv >"$out/audit.md"
cat "$out/report.md"
