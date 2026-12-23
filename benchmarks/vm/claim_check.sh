#!/bin/bash
# An unclaimed initial count must never win a place in the rank output.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /inputs/claim/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/claim.sha256)
readers=(v47 claim-{base,both,race,zero,rank,must,part,fail} "$@")
for reader in "${readers[@]}" claim-lost; do cp "/binset/$reader" "$tmp/"; done
sha256sum ./duckdb "$tmp"/claim-* "$tmp/expected"
files=("$tmp"/groups-*.parquet)
[[ ${#files[@]} == 8 ]]
while read -r op groups hash <&3; do
  from="FROM read_parquet('$tmp/groups-*.parquet') WHERE s IS NOT NULL"
  if [[ $op == ne ]]; then from+=" AND s<>''::BLOB"; fi
  sql="SELECT coalesce(n::VARCHAR,'NULL'),'0x'||hex(s),count(*) AS c $from GROUP BY s,n ORDER BY c DESC"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/oracle"
  [[ $(wc -l <"$tmp/oracle") == "$groups" && $(sort "$tmp/oracle"|sha256sum|cut -c1-64) == "$hash" ]]
  cmd=(--by s s "$op" : n)
  for sched in '' + '^'; do
    code=0
    timeout 20 "$tmp/claim-lost" "${cmd[@]}" "$sched#c64" "${files[@]}" | cat >"$tmp/out" || code=$?
    [[ $code == 2 && ! -s $tmp/out ]] || { echo "lost reservation detector missed $code"; exit 1; }
    for k in 1 7 24 64; do
      for reader in "${readers[@]}"; do
        if [[ $reader == claim-must && -z $sched ]]; then continue; fi
        echo "$op $reader $sched#c$k" >&2
        timeout 20 "$tmp/$reader" "${cmd[@]}" "$sched#c$k" "${files[@]}" >"$tmp/out"
        awk -v k="$k" -v cap=4096 -f /scripts/vm/verify_ties.awk "$tmp/oracle" "$tmp/out"
        if [[ $k == 64 ]]; then
          [[ $(sort "$tmp/out"|sha256sum|cut -c1-64) == "$hash" ]]
        fi
      done
      echo "$op $sched#c$k checked against $groups groups and all cutoff ties"
    done
  done
done 3<"$tmp/expected"
