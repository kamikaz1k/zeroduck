#!/bin/bash
# Capture the SQL sent by the measured harness on a separate, untimed run.
set -euo pipefail
cd /tmp/ml32
layout=$1
[[ $layout == u1 || $layout == u32 ]]
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
gcc -std=c11 -O2 -Wall -Wextra -Werror -DROWS -DBOUND -DGROUPED -DCAPPED -DINSPECT_RANGES /scripts/movielens/runner.c -o "$tmp/inspect"
export GROUP_ROWS
GROUP_ROWS=$(cat /inputs/ml32/audit/g256/rows)
cp /inputs/ml32/capped .
mkdir -p profiles-admin
taskset -c 0-3 "$tmp/inspect" /inputs/ml32/profiles/requests "$layout.zdi" 4 1 0 warm sum 52 "$layout"/*.parquet
while read -r profile;do
  printf 'range %s ' "$profile"
  tr -d '\n' <"profiles-admin/$profile.json"
  echo
done </inputs/ml32/profiles/cases
