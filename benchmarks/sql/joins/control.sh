#!/bin/bash
# Repeat the single-table SQL panels independently of the new join cases.
set -euo pipefail
cd "$(dirname "$0")/../../.."
reader=sql-joins
jobs=(archive:join-control:6 archive:pairs:8 archive:lists:6 other:pairs:8 other:lists:6)
if [[ ${1:-} == --compact || ${1:-} == --compact-control || ${1:-} == --compact-direct ]]; then
  reader=sql-compact
  jobs=()
  if [[ $1 != --compact-direct ]]; then
    jobs+=(archive:compact-control:6 other:compact-control:6)
  fi
  if [[ $1 != --compact-control ]]; then
    jobs+=(archive:pairs:8 archive:lists:6 other:pairs:8 other:lists:6)
  fi
  shift
elif [[ ${1:-} == --promote ]]; then
  shift
  reader=sql-buffered
  jobs=(archive:join-baseline:6 other:join-baseline:6 archive:pairs:8 archive:lists:6 other:pairs:8 other:lists:6)
fi
out=${1:-$(mktemp -d .build/sql-join-control.XXXXXXXX)}
mkdir -p "$out" .build/runtime-bin
echo "$out"
[[ ! -e $out/inputs.log ]] || { echo 'Choose a new output directory.' >&2; exit 2; }
if [[ $reader == sql-compact ]]; then
  [[ $(shasum -a 256 < .build/zeroduck-joins | cut -d' ' -f1) == b6b6f4f7a2abbc151942f8616f14164e37f998ee26e4cf3eb56487b6093ef9e6 ]]
  cp "${SQL_READER:-.build/zeroduck-shared}" .build/runtime-bin/sql-compact
  cp .build/zeroduck-joins .build/runtime-bin/sql-buffered
elif [[ $reader == sql-buffered ]]; then
  candidate=${SQL_READER:-.build/zeroduck-joins}
  # The checks and timings are for two exact builds, even when their sizes match.
  [[ $(shasum -a 256 < "$candidate" | cut -d' ' -f1) == b6b6f4f7a2abbc151942f8616f14164e37f998ee26e4cf3eb56487b6093ef9e6 ]]
  [[ $(shasum -a 256 < .build/join-bounded | cut -d' ' -f1) == 8cd67b20ac38fdcf9e8f57ccb9611c93e155dc25eee928ce92425f2808a38921 ]]
  cp "$candidate" .build/runtime-bin/sql-buffered
  cp .build/join-bounded .build/runtime-bin/sql-bounded
else
  cp .build/join-bounded .build/runtime-bin/sql-joins
  cp .build/zeroduck-sql .build/runtime-bin/sql-release
fi
benchmarks/vm/guests.sh apple bash /scripts/sql/check_inputs.sh >"$out/inputs.log"
cmp "$out/inputs.log" benchmarks/results/sql/inputs.log
for job in "${jobs[@]}"; do
  IFS=: read -r workload design rounds <<<"$job"
  for direction in forward reverse; do
    tag=$workload-$design-$direction
    echo "Starting $tag"
    .venv/bin/python benchmarks/vm/host_memory.py "$out/$tag-host.csv" "$tag" \
      benchmarks/vm/guests.sh apple bash /scripts/sql/bench.sh "$reader" \
      "$workload" "$design" "$direction" "$rounds" >"$out/$tag.csv" 2>"$out/$tag.log"
    tail -1 "$out/$tag.log"
  done
done
