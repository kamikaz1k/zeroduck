#!/bin/bash
# Run the release harness on local files. The matrix changes order across VMs.
set -euo pipefail
export LC_ALL=C
config=$1
first=$2
[[ $(nproc) == 4 && $(uname -sm) == 'Linux aarch64' ]]
[[ $first == forward || $first == reverse ]]
reader=sql-compact
rounds=8 joins=12 lists=6
case "$config" in
  release) export DUCKDB_THREADS=4 ;;
  eight)   export DUCKDB_THREADS=8; rounds=4 joins=6 lists=0 ;;
  four)    export DUCKDB_THREADS=4; rounds=4 joins=6 lists=0; reader=sql-four ;;
  *) exit 2 ;;
esac
stage=$PWD/.build/stage
out=$PWD/.build/hosted/$config
mkdir "$out"
cp "$stage/fixtures.sha256" "$out/"
cp "/binset/$reader" "$stage/reader"
echo "$config $reader $DUCKDB_THREADS $first $rounds $joins $lists" > "$out/config.txt"
cd /store/parquet
snapshot() {
  date +%s.%N
  head -1 /proc/stat
  grep -E '^(pswpin|pswpout|pgmajfault|pgpgin|pgpgout) ' /proc/vmstat
  grep -E '^(MemAvailable|SwapTotal|SwapFree):' /proc/meminfo
}
run() {
  local stem=$out/$1
  shift
  echo "$(date -u) $config ${stem##*/}"
  snapshot > "$stem.before"
  bash "$@" > "$stem.csv" 2> "$stem.log" || { tail -20 "$stem.log" >&2; return 1; }
  snapshot > "$stem.after"
  tail -1 "$stem.log"
  python3 - "$stem.csv" <<'PY'
import csv, statistics, sys
with open(sys.argv[1]) as f:
    rows = [r for r in csv.DictReader(f) if int(r['round'])]
def total(engine):
    return sum(statistics.median(int(r['us']) for r in rows if r['case']==name and r['engine']==engine)
               for name in sorted({r['case'] for r in rows}))/1000
z,d = total('sql'),total('duck')
print(f"Per-query medians: ZeroDuck {z:.2f} ms, DuckDB {d:.2f} ms, {d/z:.3f}x")
PY
}
directions=(forward reverse)
if [[ $first == reverse ]]; then directions=(reverse forward); fi
for direction in "${directions[@]}"; do
  for source in archive other; do
    run "$source-pairs-$direction" /scripts/sql/bench.sh "$reader" "$source" pairs "$direction" "$rounds"
    if ((lists)); then
      run "$source-lists-$direction" /scripts/sql/bench.sh "$reader" "$source" lists "$direction" "$lists"
    fi
  done
  run "joins-$direction" /scripts/sql/joins/guest.sh "$stage" "$direction" "$joins" cases
done
