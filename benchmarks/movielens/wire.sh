#!/bin/bash
set -euo pipefail
cd /tmp/ml32
[[ $1 =~ ^wire-[a-z0-9_-]+$ ]]
root="/inputs/ml32/$1"
if [[ ${2-} == route ]];then
  cmp probe /inputs/ml32/probe
  for layout in u32 g256;do
    test "$(sha256sum "$layout.zdi"|cut -d' ' -f1)" = "$(cut -d' ' -f1 /inputs/ml32/audit/"$layout"/index.sha256)"
    ./probe "$layout.zdi" <"$root/probes"
  done
  exit 0
fi
test "$(sha256sum zero|cut -d' ' -f1)" = 16aedd848f3efb77f071e56a34ada2ffb1bb60ad0cce89edafd17b5c09897a63
cmp groups /inputs/ml32/groups
while IFS=$'\t' read -r folder predicate mask paths;do
  IFS=, read -r -a files <<<"$paths"
  args=()
  for file in "${files[@]}";do args+=("$root/$folder/$file");done
  reader=./groups
  if [[ $mask == - ]];then mask=;reader=./zero;fi
  taskset -c 0-3 "$reader" --sql "SELECT count(*),sum(rating_x2) FROM t WHERE $predicate;" "$mask" '' "${args[@]}"
done <"$root/cases"
echo verified >&2
