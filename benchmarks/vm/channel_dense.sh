#!/bin/bash
# Check all slots are invalidated even when a nearly full table precedes a small one.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/channel_client.sh
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
[[ $# -gt 0 ]]
mkdir -p /tmp/holdout/large-keys
cp /inputs/large-keys/chunk-*.parquet /tmp/holdout/large-keys/
(cd /tmp/holdout/large-keys && sha256sum -c --quiet /inputs/large-keys.sha256)
for exe in "$@";do cp "/binset/$exe" "$tmp";done
sha256sum ./duckdb "$tmp"/*
for n in 1 4 8 27; do
  for shape in group exact;do
    scan_setup "large-$n-$shape"
    if [[ $shape == exact ]];then
      echo "$((n*(1<<20)+10))" >"$tmp/known"
    else
      for ((i=9;i>=0;i--));do printf '0x686561642D3%d,%d\n' "$i" "$(((i+2)*n))";done >"$tmp/known"
    fi
    ./duckdb -batch -bail -csv -noheader -c "SET threads=8; SET memory_limit='2800MB'; $sql" >"$tmp/$n-$shape"
    cmp "$tmp/known" "$tmp/$n-$shape"
    echo "large-$n-$shape $(sha256sum <"$tmp/known")"
  done
done
for exe in "$@";do
  for schedule in + '^';do
    : >"$tmp/calls";: >"$tmp/known"
    for item in 27-group 1-exact 4-group 8-exact 1-group 27-exact 4-exact 8-group;do
      scan_setup "large-$item"
      mode=$(("${#args[@]}"-"${#files[@]}"-1))
      args[mode]="$schedule${args[mode]:1}"
      channel_frame "${args[@]}" >>"$tmp/calls"
      { cat "$tmp/$item"; printf '.\n'; } >>"$tmp/known"
    done
    # Exhaustion after eight successes terminates without a final acknowledgement.
    scan_setup large-28-exact
    channel_frame k ne : % "$schedule@" "${files[@]}" >>"$tmp/calls"
    scan_setup large-1-group
    channel_frame "${args[@]}" >>"$tmp/calls"
    code=0
    timeout 180 "$tmp/$exe" <"$tmp/calls" >"$tmp/out" || code=$?
    [[ $code == 2 ]] || { echo "$exe status $code";exit 1; }
    cmp "$tmp/out" "$tmp/known"
    echo "$exe $schedule eight mixed responses before capacity failure matched"
  done
done
