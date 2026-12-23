#!/bin/bash
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp "/binset/${PROFILE:-profile31}" "$tmp/profile"
cp "/binset/${BASELINE:-v31}" "$tmp/table"
sha256sum "$tmp/table" ./duckdb "$tmp/profile" >&2
echo case,pc,samples
if [[ -n ${CASES:-} ]]; then read -ra scan_cases <<<"$CASES"; fi
for item in "${scan_cases[@]}"; do
  if [[ $item == check-* ]]; then
    source /scripts/vm/alternate_cases.sh
    alternate_setup "$item"
  else
    scan_setup "$item"
  fi
  # Short equality controls can finish before the first sample. Repeat the
  # *input* within a call so that the timer can fire. Keep the exact same
  # list for DuckDB, including duplicates, and leave timed trials alone.
  if [[ ${REPEAT_FILES:-1} != 1 ]]; then
    [[ $item == equal-* && ${#files[@]} == 8 && $REPEAT_FILES =~ ^(8|16|32|64)$ ]]
    [[ $sql == *"[${paths%,}]"* ]]
    prefix=("${args[@]:0:${#args[@]}-8}")
    repeated=()
    for ((j=0;j<REPEAT_FILES;j++)); do repeated+=("${files[@]}"); done
    printf -v expanded "'%s'," "${repeated[@]}"
    args=("${prefix[@]}" "${repeated[@]}")
    sql=${sql/"[${paths%,}]"/"[${expanded%,}]"}
    [[ $sql == *"[${expanded%,}]"* ]]
    item=$item-repeat$REPEAT_FILES
  fi
  "$tmp/table" "${args[@]}" >"$tmp/expected"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/result"
  if ((rank_field)); then canonicalize_rank "$tmp/expected"; canonicalize_rank "$tmp/result"; fi
  cmp "$tmp/expected" "$tmp/result"
  : >"$tmp/pcs"
  for ((i=0;i<${REPS:-6};i++)); do
    "$tmp/profile" "${args[@]}" >"$tmp/result" 2>>"$tmp/pcs"
    if ((rank_field)); then canonicalize_rank "$tmp/result"; fi
    cmp "$tmp/expected" "$tmp/result"
  done
  [[ $(($(wc -c <"$tmp/pcs") % 8)) == 0 ]]
  od -An -tu8 -w8 -v "$tmp/pcs" | sort -n | uniq -c | awk -v key="$item" '{print key","$2","$1}'
  echo "$item $(wc -c <"$tmp/pcs") $(sha256sum <"$tmp/expected")" >&2
done
