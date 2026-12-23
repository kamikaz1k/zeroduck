#!/bin/bash
# Compare every distinct key and its multiplicity, outside all latency runs.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d ./key-check.XXXXXXXX)
trap 'rm -rf "$tmp"' EXIT
cp "/binset/${READER:-table}" "$tmp/reader"
sha256sum "$tmp/reader" ./duckdb >&2
sortkeys() { sort --parallel=4 -S 192M -T "$tmp"; }
oracle() {
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; SET memory_limit='2800MB'; $1"
}
echo case,groups,rows,sha256
for item in users100 phrases100; do
  scan_setup "$item"
  oracle "$sql" >"$tmp/oracle"
  for mode in '+@' '^@'; do
    "$tmp/reader" "${args[@]/+@/$mode}" >"$tmp/output"
    cmp "$tmp/oracle" "$tmp/output"
  done
  printf '%s,%s,,' "$item" "$(cat "$tmp/oracle")"
  sha256sum <"$tmp/oracle" | cut -d' ' -f1
done
scan_setup top100
oracle "SELECT '0x'||hex(SearchPhrase),count(*) $from WHERE SearchPhrase<>'' GROUP BY SearchPhrase;" |
  sortkeys >"$tmp/oracle"
for mode in '+#' '^#'; do
  "$tmp/reader" "${args[@]/+#10/$mode}" | sortkeys | cmp "$tmp/oracle" -
done
awk -F, '{n+=$2} END {printf "Q13,%d,%d,",NR,n}' "$tmp/oracle"
sha256sum <"$tmp/oracle" | cut -d' ' -f1
