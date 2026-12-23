#!/bin/bash
set -euo pipefail
if [[ $1 == apple ]]; then cd /store/parquet; else cd /tmp/parquet; fi
export HOME=/tmp LC_ALL=C
source /scripts/runtime_cases.sh
setup "$2" "${3:-1}"
here=$(mktemp -d /tmp/duck-prof.XXXXXX)
echo "$here" >&2
./table "${args[@]}" >"$here/ref"
{ echo "SET threads=$threads;"; for ((i=0;i<${REPS:-24};i++)); do echo "$sql"; cat "$here/ref" >>"$here/expected"; done; } >"$here/queries"
gprofng collect app -p hi -a off -o "$here/db.er" "$PWD/duckdb" -batch -bail -csv -noheader <"$here/queries" >"$here/data"
sed '1{/^Creating experiment directory /d;}' "$here/data" >"$here/rows"
cmp "$here/expected" "$here/rows"
gprofng display text -limit 25 -functions "$here/db.er"
gprofng display text -limit 80 -pcs "$here/db.er"
