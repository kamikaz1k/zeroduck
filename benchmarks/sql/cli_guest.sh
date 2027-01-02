#!/bin/bash
# Exercise the public Bash paths on the actual sharded inputs. No timing.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits ZEROLANG_READER=default
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp -R "$1/." "$tmp/"
mkdir -p "$tmp/.build" "$tmp/bin"
export ZERODUCK_SQL_READER=${3:-default}
image="$tmp/${4:-bin/zeroduck}"
cp "$tmp/reader" "$image"
chmod +x "$image" "$tmp/table" "$tmp/zeroduck"
echo "reader $(sha256sum < "$image")"
if [[ ${2:-} == --joins ]]; then
  source /scripts/sql/joins/cli.sh
  exit 0
fi
seen=0
while IFS=$'\t' read -r name expected statement; do
  scan_setup "$name"
  # FROM t is the portable spelling. The adapter canonicalizes paths,
  # while the native CLI binds the supplied argument bytes. Match the
  # spelling of both the SQL and the file list for this equivalence test.
  if [[ $name == taxi ]]; then
    relative="'taxi/"
    absolute="'$PWD/taxi/"
    sql=${sql//"$relative"/"$absolute"}
    files=("${files[@]/#/$PWD/}")
  fi
  for query in "$statement" "$sql"; do
    "$tmp/zeroduck" -q "$query" -- "${files[@]}" </dev/null >"$tmp/one"
    printf '%s\n.quit\n' "$query" | "$tmp/zeroduck" -- "${files[@]}" >"$tmp/prompt"
    for path in "$tmp/one" "$tmp/prompt"; do
      if ((rank_field)); then canonicalize_rank "$path"; fi
      observed=$(sha256sum < "$path")
      [[ ${observed%% *} == "$expected" ]] || { echo "Unexpected answer for $name" >&2; exit 1; }
    done
    cmp -s "$tmp/one" "$tmp/prompt"
    if [[ $ZERODUCK_SQL_READER == default ]]; then
      "$image" -q "$query" -- "${files[@]}" </dev/null >"$tmp/direct"
      if ((rank_field)); then canonicalize_rank "$tmp/direct"; fi
      cmp -s "$tmp/one" "$tmp/direct"
    fi
    digest=$(printf %s "$query" | sha256sum)
    printf '%s %s %s %s\n' "$name" "${#files[@]}" "$expected" "${digest%% *}"
  done
  ((seen+=1))
done </scripts/sql/cases.tsv
[[ $seen == 18 ]]
echo 'verified 36 one-shot queries and 36 REPL queries'
