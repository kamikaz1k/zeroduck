#!/bin/bash
# Verify all fields under equal tags, a single start slot and forced wraparound.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /inputs/slot-pairs/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/slot-pairs.sha256)
readers=(v47 slots-{four,two,one,clash,wrap,replay,limit} "$@")
for exe in "${readers[@]}"; do cp "/binset/$exe" "$tmp/"; done
sha256sum ./duckdb "$tmp/expected" "$tmp/slots-"*
while read -r shape composite distinct <&3; do
  files=("$tmp"/"$shape"-*.parquet)
  [[ ${#files[@]} == 8 ]]
  from="FROM read_parquet('$tmp/$shape-*.parquet') WHERE s IS NOT NULL"
  for mode in '#c64' '#d' '#d2:64'; do
    if [[ $mode == '#c64' ]]; then
      field=3
      hash=$composite
      sql="SELECT coalesce(u::VARCHAR,'NULL'),'0x'||hex(s),count(*) AS n $from GROUP BY s,u ORDER BY n DESC LIMIT 64"
    else
      field=2
      hash=$distinct
      sql="SELECT '0x'||hex(s),count(DISTINCT u) $from GROUP BY s"
    fi
    ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" | sort >"$tmp/ref"
    [[ $(sha256sum <"$tmp/ref"|cut -c1-64) == "$hash" ]]
    for sched in '' + '^'; do
      for exe in "${readers[@]}"; do
        echo "$shape $exe $sched$mode" >&2
        # A two-pass subset can fit into the artificial 2,048-record
        # limit, so force exhaustion only on the single-pass shared set.
        if [[ $exe == slots-limit && $mode != '#c64' && ( $mode != '#d' || -n $sched ) ]]; then continue; fi
        code=0
        timeout 60 "$tmp/$exe" --by s s starts_with : u "$sched$mode" "${files[@]}" | cat >"$tmp/out" || code=$?
        if [[ $exe == slots-limit ]]; then
          [[ $code == 2 && ! -s $tmp/out ]] || { echo "unexpected capacity $code"; exit 1; }
        else
          [[ $code == 0 ]]
          sort -s -C -t, -k"$field,${field}nr" "$tmp/out"
          sort "$tmp/out" | cmp "$tmp/ref" -
        fi
      done
      echo "$shape $sched$mode matched $hash"
    done
  done
done 3<"$tmp/expected"
