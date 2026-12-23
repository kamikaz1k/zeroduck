#!/bin/bash
# Compare isolated requests with the same requests in one process.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/alternate_cases.sh
source /scripts/vm/channel_client.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for key in original ip referer prefix; do
  alternate_setup "check-$key"
  channel_frame "${args[@]}" >"$tmp/$key"
  args[4]=@
  channel_frame "${args[@]}" >"$tmp/$key-serial"
done
cat "$tmp/referer-serial" "$tmp/referer" >"$tmp/serial-parallel"
cat "$tmp/original" "$tmp/original" "$tmp/ip" "$tmp/serial-parallel" >"$tmp/mixed"
cat "$tmp/referer" "$tmp/referer" >"$tmp/twice"
for exe in "$@";do
  cp "/binset/$exe" "$tmp/"
  sha256sum "$tmp/$exe" >&2
  for key in referer prefix serial-parallel twice mixed; do
    code=0
    timeout 18 "$tmp/$exe" <"$tmp/$key" >"$tmp/out" || code=$?
    printf '%-18s %-18s %3s %3s bytes ' "$exe" "$key" "$code" "$(wc -c <"$tmp/out")"
    tr '\n' ' ' <"$tmp/out"
    echo
  done
done
