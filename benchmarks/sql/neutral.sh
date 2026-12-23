#!/bin/bash
# Separate single-shard CPU diagnostic. No changes to files or VM settings.
# Check both predicate forms on a required-to-match input and rotate seats.
set -euo pipefail
export LC_ALL=C
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /binset/v47 "$tmp/v47"
cp "/binset/$1" "$tmp/sql"
sha256sum "$tmp/v47" "$tmp/sql" >&2
file=hits/0.parquet
q='SELECT RegionID,count(DISTINCT UserID) n FROM t'
end='GROUP BY RegionID ORDER BY n DESC LIMIT 10;'
TIMEFORMAT='%R,%U,%S'
order=(0123 1032 3201 2310 2130 1203 0321 3012 3102 1320 2031 0213)
labels=(v47-defined v47-all sql-defined sql-all)
echo round,seat,engine,seconds,user,system
"$tmp/v47" RegionID nn 0 UserID '+#d10' "$file" | sort >"$tmp/ref"
for ((r=0;r<=24;r++)); do
  seq=0123
  if ((r)); then seq=${order[(r-1)%12]}; fi
  for ((seat=0;seat<4;seat++)); do
    engine=${labels[${seq:seat:1}]}
    case $engine in
      v47-defined) args=("$tmp/v47" RegionID nn 0 UserID '+#d10') ;;
      v47-all) args=("$tmp/v47" RegionID nn '0|nu0' UserID '+#d10') ;;
      sql-defined) args=("$tmp/sql" --sql "$q WHERE RegionID IS NOT NULL $end" '' '') ;;
      sql-all) args=("$tmp/sql" --sql "$q $end" '' '') ;;
    esac
    { time "${args[@]}" "$file" >"$tmp/out"; } 2>"$tmp/time"
    sort "$tmp/out" -o "$tmp/out"
    cmp -s "$tmp/ref" "$tmp/out"
    printf '%s,%s,%s,%s\n' "$r" "$seat" "$engine" "$(<"$tmp/time")"
  done
done
