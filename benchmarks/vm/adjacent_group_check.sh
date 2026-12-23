#!/bin/bash
# Check the destination of every selected measure, including query cutoffs.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /inputs/adjacent-group/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/adjacent-group.sha256)
readers=(stream-direct adjacent-{off,wide,all} "$@")
for exe in "${readers[@]}" adjacent-{hit,long,wrong}; do
  cp "/binset/$exe" "$tmp/"
  sha256sum "$tmp/$exe"
done
sha256sum ./duckdb "$tmp/expected"
ok=0; stops=0; wrong=0
test_group() {
  status=0
  timeout 45 "$tmp/$1" --by s s ne : n "$2" "$file" >"$tmp/out" || status=$?
}
verify_group() {
  [[ $status == 0 ]]
  if [[ $count == 0 ]]; then
    [[ ! -s $tmp/out ]]
  elif [[ $kind == '#d' ]]; then
    sort -s -C -t, -k2,2nr "$tmp/out"
    sort "$tmp/out" | cmp "$tmp/ref" -
  else
    awk -v k=64 -f /scripts/vm/verify_ties.awk "$tmp/duck" "$tmp/out"
  fi
  ok=$((ok+1))
}
while read -r name label keys pairs dsum csum <&3; do
  file="$tmp/$name.parquet"
  for kind in '#d' '#c64'; do
    if [[ $kind == '#d' ]]; then
      sql="SELECT '0x'||hex(s),count(DISTINCT n) c"
      by="s"
      digest=$dsum
      count=$keys
    else
      sql="SELECT coalesce(n::VARCHAR,'NULL'),'0x'||hex(s),count(*) c"
      by="s,n"
      digest=$csum
      count=$pairs
    fi
    ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql FROM read_parquet('$file') WHERE s<>''::BLOB GROUP BY $by ORDER BY c DESC;" >"$tmp/duck"
    sort "$tmp/duck" >"$tmp/ref"
    [[ $(wc -l <"$tmp/ref") == "$count" && $(sha256sum <"$tmp/ref" | cut -c1-64) == "$digest" ]]
    for exe in "${readers[@]}"; do
      for sched in '' + '^'; do
        echo "$name $exe $sched$kind" >&2
        test_group "$exe" "$sched$kind"
        verify_group
      done
    done
    for exe in adjacent-hit adjacent-long; do
      echo "$name $exe $kind" >&2
      test_group "$exe" "$kind"
      case "$label/$exe" in
        short/adjacent-long|nullable/adjacent-long|empty/*|different/*|pages/*|queue16/*)
          verify_group;;
        *)
          [[ $status == 2 && ! -s $tmp/out ]]
          stops=$((stops+1));;
      esac
    done
    if [[ $label == different && $kind == '#d' ]]; then
      test_group adjacent-wrong "$kind"
      [[ $status == 0 && $(wc -l <"$tmp/out") -lt $keys ]]
      wrong=$((wrong+1))
    fi
    echo "$name $kind checked against $count groups"
  done
done 3<"$tmp/expected"
[[ $wrong == 2 ]]
echo "$ok outputs, $stops detected reuses and $wrong caught comparison errors"
