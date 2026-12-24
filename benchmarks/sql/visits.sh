#!/bin/bash
# Isolate entry into the five UADDLP sites. Never time these builds.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
sha256sum /binset/{sql-release,sql-visits,sql-visit,control-across,control-pair} /scripts/sql/cases.tsv >&2
for name in across pair; do
  status=0
  "/binset/control-$name" || status=$?
  [[ $status == 1 ]]
  echo "$name exited $status" >&2
done
echo "case,text_sha256,answer_sha256,sites,sum,marked_sum,visits_9409"
n=0
while IFS=$'\t' read -r item digest statement; do
  scan_setup "$item"
  text=$(printf %s "$sql" | sha256sum)
  trace=
  for pass in 1 2; do
    /binset/sql-visits --sql "$sql" '' '' "${files[@]}" >"$tmp/result" 2>"$tmp/markers"
    if ((rank_field)); then canonicalize_rank "$tmp/result"; fi
    found=$(sha256sum <"$tmp/result")
    [[ ${found%% *} == "$digest" ]]
    [[ $(tr -d ABCDE <"$tmp/markers" | wc -c) -eq 0 ]]
    sites=$(fold -w 1 <"$tmp/markers" | sort -u | tr -d '\n')
    if ((pass == 2)); then [[ $sites == "$trace" ]]; fi
    trace=$sites
  done
  a= b= delta=
  case "$item" in
    taxi|regions|lineitem)
      [[ $sites == *E* ]]
      /binset/sql-release --sql "$sql" '' '' "${files[@]}" >"$tmp/plain"
      cmp "$tmp/plain" "$tmp/result"
      /binset/sql-visit --sql "$sql" '' '' "${files[@]}" >"$tmp/counter"
      # Deliberately add one to the SUM on each visit, including its
      # duplicate in the rational. Check every other field against release.
      a=$(cut -d, -f2 "$tmp/plain")
      b=$(cut -d, -f2 "$tmp/counter")
      [[ $a =~ ^[0-9]+$ && $b =~ ^[0-9]+$ && $b -gt $a ]]
      sed "s/,$b,/,$a,/;s/,$b\\//,$a\\//" "$tmp/counter" | cmp - "$tmp/plain"
      delta=$((b-a)) ;;
  esac
  echo "$item,${text%% *},$digest,$sites,$a,$b,$delta"
  ((++n))
done < /scripts/sql/cases.tsv
[[ $n == 18 ]]
echo "verified $n statements twice" >&2
