#!/bin/bash
set -euo pipefail
cd /tmp/ml32
layout=$1
[[ $layout == u1 || $layout == u32 ]]
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
gcc -std=c11 -O2 -Wall -Wextra -Werror /scripts/movielens/planner.c -o "$tmp/diagnostic"
mkdir -p profiles-admin
audit=/inputs/ml32/audit/g256
test "$(sha256sum g256.zdi |cut -d' ' -f1)" = "$(cut -d' ' -f1 "$audit/index.sha256")"
src=/inputs/ml32/profiles/requests
if [[ ${2-} == smoke ]];then
  grep -E '^(rare000|mid000)\s' "$src" >"$tmp/requests"
  src=$tmp/requests
fi
taskset -c 0-3 "$tmp/diagnostic" "$src" "$(cat "$audit/rows")" "$layout"/*.parquet
while read -r id rest;do
  for a in {0..3};do
    printf 'profile %s %d ' "$id" "$a"
    tr -d '\n' <"profiles-admin/pc-$id-$a.json"
    echo
  done
done <"$src"
