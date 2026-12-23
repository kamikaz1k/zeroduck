#!/bin/bash
# Make tag rejection impossible and require exact agreement through the last byte.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
bash /scripts/vm/cover_check.sh direct-index-next joined-{pair,wide,lazy} clash-{pair,wide,lazy}
cp /binset/clash-partial "$tmp/bad"
sha256sum "$tmp/bad"
missed=0
for batch in {0..4}; do
  files=(/inputs/cover/cover-"$batch"-*.parquet)
  read -r groups hash <"/inputs/cover/cover-$batch.txt"
  for sched in + '^'; do
    got=$(timeout 75 "$tmp/bad" s ne : % "$sched@" "${files[@]}")
    [[ $got =~ ^[0-9]+$ && $got -lt $groups ]]
    timeout 75 "$tmp/bad" --by s s ne : '*' "$sched#" "${files[@]}" | sort >"$tmp/out"
    [[ $(wc -l <"$tmp/out") == "$got" && $(sha256sum <"$tmp/out" | cut -c1-64) != "$hash" ]]
    echo "Detected $batch $sched with $got groups instead of $groups"
    missed=$((missed+2))
  done
done
[[ $missed == 20 ]]
echo "140 matched outputs and $missed partial-key errors detected"
