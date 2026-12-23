#!/bin/bash
# Each diagnostic differs at a single dispatch or failed store.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /inputs/direct/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/direct.sha256)
for exe in fused-{once,retry,group,scalar,forced}; do
  cp "/binset/$exe" "$tmp/"
  sha256sum "$tmp/$exe"
done
sha256sum ./duckdb "$tmp/expected"
tested=0
rejected=0
while read -r shape op kind hash <&3; do
  [[ $shape == plain || $shape == dict ]] || continue
  [[ $op == ne ]] || continue
  files=("$tmp"/"$shape"-*.parquet)
  [[ ${#files[@]} == 8 ]]
  from="FROM read_parquet('$tmp/$shape-*.parquet') WHERE s IS NOT NULL AND s<>''::BLOB"
  cmd=(--by s s ne : n)
  case $kind in
    scalar) cmd=(s ne : %); mode=@; sql="SELECT count(DISTINCT s) $from" ;;
    counts) cmd[5]='*'; mode='#'; sql="SELECT '0x'||hex(s),count(*) $from GROUP BY s" ;;
    distinct) mode='#d'; sql="SELECT '0x'||hex(s),count(DISTINCT n) $from GROUP BY s" ;;
    composite) mode='#c64'; sql="SELECT coalesce(n::VARCHAR,'NULL'),'0x'||hex(s),count(*) $from GROUP BY s,n" ;;
    *) exit 2 ;;
  esac
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" | sort >"$tmp/oracle"
  [[ $(sha256sum <"$tmp/oracle" | cut -c1-64) == "$hash" ]]
  for sched in '' + '^'; do
    for exe in fused-{once,retry,group,scalar,forced}; do
      echo "$shape $kind $sched$mode $exe" >&2
      status=0
      timeout 35 "$tmp/$exe" "${cmd[@]}" "$sched$mode" "${files[@]}" >"$tmp/out" || status=$?
      if [[ $exe == fused-forced ||
          ( $shape == plain && $exe == fused-group && ( $kind == distinct || $kind == composite ) ) ||
          ( $shape == plain && $exe == fused-scalar && $kind == scalar ) ]]; then
        [[ $status == 2 && ! -s $tmp/out ]] || { echo "missed route, status $status"; exit 1; }
        rejected=$((rejected+1))
      else
        [[ $status == 0 ]] || { echo "unexpected exit $status"; exit 1; }
        sort "$tmp/out" | cmp "$tmp/oracle" -
      fi
      tested=$((tested+1))
    done
  done
  echo "$shape $kind $hash"
done 3<"$tmp/expected"
[[ $tested == 120 && $rejected == 33 ]]
echo "$tested results including $rejected deliberate failures, all matched"
