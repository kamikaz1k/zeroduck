#!/bin/bash
# Replay the v32 grouping study on the existing persistent Apple guest.
set -euo pipefail
cd "$(dirname "$0")/../.."
g=benchmarks/vm/guests.sh
out=$(mktemp -d .build/rank-run.XXXXXX)
echo "Saving results to $out"
bash tests/layout.sh >"$out/layout.log"
cp .build/monotonic .build/runtime-bin/
cp .build/rank/{v32,rank-*,group-*,mix-*} .build/runtime-bin/
"$g" apple test -x /binset/v32
.venv/bin/python benchmarks/vm/rank_data.py >"$out/pruning.csv"
"$g" apple bash /scripts/vm/rank_check.sh >"$out/collisions.log"
cases=(original37 original38 {many,spread}-{dense,sparse}-NONE-group
  {URL,Title}-dense-NONE-group {URL,Title}-sparse-SNAPPY-group {URL,Title}-dense-SNAPPY-group)
reverse=()
for ((i=${#cases[@]}-1;i>=0;i--)); do reverse+=("${cases[i]}"); done
extended=("${reverse[@]}" {many,spread}-{dense,sparse}-SNAPPY-group Q38 Q37)
profile() {
  "$g" apple env PROFILE="$1" ROUNDS="$2" CASES="$3" bash /scripts/vm/rank_profile.sh >"$out/$4.csv" 2>"$out/$4.log"
}
trial() {
  local name=$1 n=$2 select=$3 schedules=0
  if [[ $name == schedules ]]; then schedules=1; fi
  shift 3
  "$g" apple env BASELINE=v32 ROUNDS="$n" CASES="$select" SCHEDULES="$schedules" \
    bash /scripts/vm/scan_trials.sh apple "$@" >"$out/$name.csv" 2>"$out/$name.log"
}
profile rank-v32 5 '' events
profile rank-v32 3 'phrases8 phrases100' distinct-v32
profile rank-local 3 'phrases8 phrases100' distinct-local
for name in tag 8m mix local; do
  label=$name
  if [[ $name == 8m ]]; then label=bank; fi
  profile "rank-$name" 3 "${cases[*]}" "$label-events"
done
for pair in group-tag:groups group-8m:bank-groups mix-8m:mix-groups mix-local:local-groups; do
  label=${pair#*:}
  "$g" apple env READER="${pair%:*}" bash /scripts/vm/scan_groups.sh >"$out/$label.csv" 2>"$out/$label.log"
  cmp "$out/$label.csv" benchmarks/results/arm-scan/final-groups.csv
done
trial schedules 12 'original37 original38 Q37 Q38'
trial probe 8 "${cases[*]}" group-word group-wide
trial tag-repeat 8 "${reverse[*]}" group-tag group-tag-eq
trial bank 8 "${cases[*]}" group-8m group-16m
trial mix 10 "${cases[*]}" mix-8m mix-16m mix-32m
trial local 8 "${extended[*]}" group-local mix-local
trial phrases 6 'phrases8 top8 models8 phrases100' mix-local
trial recheck 10 'phrases100 original37 original38 URL-dense-SNAPPY-group many-dense-NONE-group spread-sparse-NONE-group' mix-local mix-16m mix-32m
.venv/bin/python benchmarks/vm/rank_report.py "$out" >"$out/tables.md"
