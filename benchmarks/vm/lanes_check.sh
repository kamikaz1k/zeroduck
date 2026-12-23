#!/bin/bash
# Compare all keys, including the partitioned modes and a forced collision.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /inputs/lanes/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/lanes.sha256)
readers=(v47 lanes-{serial,pair,bound,clash} "$@")
for exe in "${readers[@]}" lanes-hit; do
  cp "/binset/$exe" "$tmp/"
  sha256sum "$tmp/$exe"
done
sha256sum ./duckdb "$tmp/expected"
checked=0; rejected=0
run_lanes() {
  local reader=$1 expect=$2 status=0
  shift 2
  timeout 90 "$tmp/$reader" "$@" >"$tmp/out" || status=$?
  if [[ $expect == reject ]]; then
    [[ $status == 2 && ! -s $tmp/out ]]
    rejected=$((rejected+1))
    return 0
  fi
  [[ $status == 0 ]] || { echo "exit $status for $reader $*" >&2; exit 1; }
  case $expect in
    all) sort "$tmp/out" | cmp "$tmp/sorted" - ;;
    rank) awk -v k=10 -f /scripts/vm/verify_ties.awk "$tmp/oracle" "$tmp/out" ;;
    *) printf '%s\n' "$expect" | cmp - "$tmp/out" ;;
  esac
  checked=$((checked+1))
}
for width in 32 33 1048576 1048577; do
  for exe in "${readers[@]}" lanes-hit; do
    echo "width $width $exe" >&2
    expect=1
    if [[ $width == 1048577 || ( $exe == lanes-hit && $width -gt 32 ) ]]; then expect=reject; fi
    run_lanes "$exe" "$expect" s ne : % @ "$tmp/width-$width.parquet"
  done
done
while read -r shape task count digest <&3; do
  files=("$tmp"/"$shape"-*.parquet)
  [[ ${#files[@]} == 8 ]]
  from="FROM read_parquet('$tmp/$shape-*.parquet') WHERE s<>''::BLOB"
  sql='count(*)'; measure='*'; kind='#'
  if [[ $task == distinct ]]; then sql='count(DISTINCT n)'; measure=n; kind='#d'; fi
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; SELECT '0x'||hex(s),$sql AS cnt $from GROUP BY s ORDER BY cnt DESC" >"$tmp/oracle"
  sort "$tmp/oracle" >"$tmp/sorted"
  [[ $(sha256sum <"$tmp/sorted" | cut -d' ' -f1) == "$digest" && $(wc -l <"$tmp/sorted") == "$count" ]]
  for exe in "${readers[@]}"; do
    for sched in '' + '^'; do
      echo "$shape $task $exe $sched" >&2
      run_lanes "$exe" all --by s s ne : "$measure" "$sched$kind" "${files[@]}"
      if [[ $task == count ]]; then
        run_lanes "$exe" "$count" s ne : % "$sched@" "${files[@]}"
        run_lanes "$exe" rank --by s s ne : '*a' "$sched#10" "${files[@]}"
        run_lanes "$exe" "$count" s ne : %2 "$sched@" "${files[@]}"
        run_lanes "$exe" rank --by s s ne : '*4' "$sched#10" "${files[@]}"
      else
        run_lanes "$exe" rank --by s s ne : n "$sched#d8:10" "${files[@]}"
      fi
    done
  done
  echo "$shape $task $count matched $digest"
done 3<"$tmp/expected"
[[ $rejected == $((${#readers[@]}+3)) && $checked == $((45*${#readers[@]}+1)) ]]
echo "$checked results and $rejected expected rejections"
