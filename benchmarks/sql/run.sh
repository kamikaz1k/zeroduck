#!/bin/bash
# Host driver. See README.md for the isolated guest and staged datasets.
set -euo pipefail
cd "$(dirname "$0")/../.."
case ${1:-main} in
  main) modes=(pairs pairs pairs lists); rounds=(8 8 8 6); source_mode=archive ;;
  cross|change) modes=("$1"); rounds=(6); source_mode=archive ;;
  compare) modes=(cross cross-lists); rounds=(6 6); source_mode=archive ;;
  bound|paths) modes=(pairs); rounds=(6); source_mode=$1 ;;
  other) modes=(pairs lists); rounds=(8 8); source_mode=other ;;
  *) echo 'Usage: bash benchmarks/sql/run.sh [main|cross|change|compare|bound|paths|other] [new-output-directory]' >&2; exit 2 ;;
esac
out=${2:-$(mktemp -d .build/sql-run.XXXXXXXX)}
echo "$out"
mkdir -p "$out" .build/runtime-bin
[[ ! -e $out/layout.log ]] || { echo 'Choose a new output directory.' >&2; exit 2; }
bash tests/sql/layout.sh >"$out/layout.log"
cp .build/zeroduck-sql .build/runtime-bin/sql-release
for ((i=0; i<${#modes[@]}; i++)); do
  design=${modes[i]}
  tag=$source_mode-$design
  if [[ $source_mode == archive && $design == pairs ]]; then tag="$tag-$((i+1))"; fi
  for direction in forward reverse; do
    prefix="$out/$tag-$direction"
    echo "Starting $tag $direction"
    .venv/bin/python benchmarks/vm/host_memory.py "$prefix-host.csv" "$tag-$direction" \
      benchmarks/vm/guests.sh apple bash /scripts/sql/bench.sh sql-release \
      "$source_mode" "$design" "$direction" "${rounds[i]}" >"$prefix.csv" 2>"$prefix.log"
    tail -1 "$prefix.log"
  done
done
