#!/bin/bash
# Untimed. The marker distinguishes the intentionally stopped path from errors.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
source /scripts/vm/alternate_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
(( $# ))
engines=(idle refs index queue extra)
for e in "${engines[@]}"; do cp "/binset/reach-$e" "$tmp/"; done
sha256sum ./duckdb "$tmp"/reach-* >&2
echo case,answer,reader,hits,status
for item in "$@"; do
  if [[ $item == check-* ]]; then alternate_setup "$item"; else scan_setup "$item"; fi
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/ref"
  if ((rank_field)); then canonicalize_rank "$tmp/ref"; fi
  hash=$(sha256sum <"$tmp/ref"|cut -d' ' -f1)
  for e in "${engines[@]}"; do
    code=0
    timeout 120 "$tmp/reach-$e" "${args[@]}" 2>"$tmp/hit" | cat >"$tmp/result" || code=$?
    echo "$item $e returned $code" >&2
    n=$(wc -l <"$tmp/hit")
    if [[ $code == 0 ]]; then
      [[ ! -s $tmp/hit ]]
      if ((rank_field)); then canonicalize_rank "$tmp/result"; fi
      cmp "$tmp/ref" "$tmp/result" >&2
    else
      [[ $code == 2 && $n -gt 0 && $e != idle && ! -s $tmp/result ]]
      [[ $(wc -c <"$tmp/hit") == $((4*n)) ]]
      awk '$0 != "hit" {exit 1}' "$tmp/hit"
    fi
    echo "$item,$hash,$e,$n,$code"
  done
done
