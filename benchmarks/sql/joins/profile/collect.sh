#!/bin/bash
# Run inside the Apple guest. Main time comparisons use guest.sh instead.
set -euo pipefail
export LC_ALL=C HOME=/tmp
src=$1
rounds=${2:-12}
[[ $rounds =~ ^[0-9]+$ && $rounds -gt 0 && $((rounds%2)) == 0 ]]
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp "$src"/*.parquet "$src"/fixtures.sha256 "$src"/holdout.tsv "$tmp/"
probes=(time pc)
readers=({groups,files}-{pc,time})
extra='total-gap'
if [[ ${COLUMNS_ONLY:-0} == 1 ]]; then
  probes=(column)
  readers=(old-column new-column)
  extra='(total-gap|key-dense)'
fi
for reader in "${readers[@]}"; do
  cp "$src/$reader" "$tmp/"
  chmod u+x "$tmp/$reader"
done
(cd "$tmp"; sha256sum -c --quiet fixtures.sha256; sha256sum fixtures.sha256 holdout.tsv "${readers[@]}" >&2)
root=/scripts/sql/joins
source "$root/inputs.sh"
declare -A expected
while read -r name hash; do expected[$name]=$hash; done < <(cat "$root/answers.txt" "$root/holdout-answers.txt")
while IFS=$'\t' read -r name kind build sql; do
  if [[ -n ${ONLY:-} && " $ONLY " != *" $name "* ]]; then continue; fi
  join_input_files "$tmp" "$kind" "$build"
  printf -v paths "'%s'," "${files[@]}"
  ./duckdb -batch -bail -csv -noheader -nullvalue NULL -c \
    "SET threads=8; CREATE TEMP VIEW t AS SELECT * FROM read_parquet([${paths%,}]); CREATE TEMP VIEW d AS SELECT * FROM read_parquet('$dimension'); $sql" > "$tmp/expected"
  hash=$(sha256sum < "$tmp/expected")
  [[ ${hash%% *} == "${expected[$name]}" ]]
  for ((r=1;r<=rounds;++r)); do
    modes=(files groups)
    if ((r%2==0)); then modes=(groups files); fi
    if [[ ${COLUMNS_ONLY:-0} == 1 ]]; then
      modes=(old new)
      if ((r%2==0)); then modes=(new old); fi
    fi
    for probe in "${probes[@]}"; do
      for mode in "${modes[@]}"; do
        "$tmp/$mode-$probe" --sql "$sql" '' "$dimension" "${files[@]}" > "$tmp/out" 2> "$tmp/raw"
        cmp "$tmp/out" "$tmp/expected" >&2
        n=$(wc -c < "$tmp/raw")
        ((n>=864 && (n%16)==0))
        if [[ $probe == time ]]; then ((n==864)); fi
        echo "run $name $mode $probe $r $n"
        od -An -tu8 -w16 -v "$tmp/raw"
      done
    done
  done
  echo "verified $name ${hash%% *}" >&2
done < <(cat "$root/cases.tsv"; grep -E "^(supplier|random)-$extra[[:space:]]" "$tmp/holdout.tsv")
