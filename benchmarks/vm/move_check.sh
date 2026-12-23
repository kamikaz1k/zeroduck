#!/bin/bash
# Exercise every vector residue, equal hash tags, adjacent keys, and
# a missing final store. Even the shortest batch includes 32-byte keys.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
bash /scripts/vm/cover_check.sh direct-index-next move-{tail,head,stream} same-{tail,head,stream}
cp /binset/move-{short,stop} "$tmp/"
sha256sum "$tmp"/move-{short,stop}
caught=0
stops=0
for batch in {0..4}; do
  files=(/inputs/cover/cover-"$batch"-*.parquet)
  [[ ${#files[@]} == 4 ]]
  read -r groups hash <"/inputs/cover/cover-$batch.txt"
  for sched in '' + '^'; do
    status=0
    timeout 60 "$tmp/move-stop" --by s s ne : '*' "$sched#" "${files[@]}" >"$tmp/out" || status=$?
    [[ $status == 2 && ! -s $tmp/out ]]
    stops=$((stops+1))
    timeout 60 "$tmp/move-short" --by s s ne : '*' "$sched#" "${files[@]}" | sort >"$tmp/out"
    [[ -s $tmp/out && $(sha256sum <"$tmp/out" | cut -c1-64) != "$hash" ]]
    caught=$((caught+1))
    echo "Detected a missing last pair in batch $batch ($groups expected keys) $sched"
  done
done
[[ $stops == 15 && $caught == 15 ]]
echo "140 matched results, $stops controlled exits and $caught incomplete copies detected"
