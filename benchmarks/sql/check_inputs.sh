#!/bin/bash
# Run inside the data guest, from /store/parquet. Check all files used by
# the SQL suite, including those staged separately from the named volume.
set -euo pipefail
export LC_ALL=C
[[ $PWD == /store/parquet ]]
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
awk '$2 ~ /^(hits\/|taxi\/|\/tmp\/holdout\/)/ {print}' \
  /scripts/results/arm-scan/apple-holdout.sha256 \
  /scripts/results/vm/files.sha256 >"$tmp/inputs"
[[ $(wc -l <"$tmp/inputs") == 140 ]]
[[ $(awk '{print $2}' "$tmp/inputs" | sort -u | wc -l) == 140 ]]
sha256sum -c "$tmp/inputs"
