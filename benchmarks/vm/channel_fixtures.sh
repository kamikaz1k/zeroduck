#!/bin/bash
# Switch argument lists for every valid case without restarting the reader.
set -euo pipefail
export LC_ALL=C HOME=/tmp
source /scripts/vm/channel_client.sh
cd /bench/query-tests
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir "$tmp/answers"
reader=/bench/runtime-bin/$1
sha256sum "$reader"
stream="$tmp/requests"
: >"$stream"
: >"$tmp/ids"
passed=0 rejected=0
declare -a first
# Append after a known success. A failed request must end the session
# before the valid final request, even when it is already in the pipe.
must_stop() {
  local code=0
  timeout 15 "$reader" <"$tmp/bad" >"$tmp/out" || code=$?
  [[ $code == 2 ]] && cmp -s "$tmp/good" "$tmp/out" ||
    { echo "$1 terminal error failed with status $code"; exit 1; }
}
while IFS=$'\t' read -r id column op value measure mode paths prefix; do
  if [[ ${QUICK:-0} == 1 && $id -gt 12 ]]; then
    case "$mode" in *'#c'*|*'#d'*) ;; *) continue ;; esac
  fi
  read -ra files <<<"$paths"
  read -ra extra <<<"$prefix"
  args=("${extra[@]}" "$column" "$op" "$value" "$measure")
  if [[ $mode != simple ]]; then args+=("$mode"); fi
  args+=("${files[@]}")
  if [[ $id == 0 ]]; then
    first=("${args[@]}")
    { cat expected/0;printf '.\n'; } >"$tmp/good"
  fi
  if [[ ! -f expected/$id ]]; then
    { channel_frame "${first[@]}"; channel_frame "${args[@]}"; channel_frame "${first[@]}"; } >"$tmp/bad"
    must_stop "$id"
    ((++rejected))
  else
    channel_frame "${args[@]}" >>"$stream"
    sortfield=0
    if [[ $measure == '*' && $mode == *'#'* ]]; then sortfield=2; fi
    printf '%s %s\n' "$id" "$sortfield" >>"$tmp/ids"
    ((++passed))
  fi
done <table-cases
if [[ ${QUICK:-0} == 0 ]]; then ((passed+rejected==5435)); fi
((passed>20 && rejected>0))
echo "Prepared $passed consecutive requests and $rejected terminal error tests"
# Frame boundaries are unambiguous. Keys are hex, remaining fields numeric or NULL.
timeout 480 "$reader" <"$stream" >"$tmp/out" || {
  echo "stream failure after $(grep -cxF . "$tmp/out") complete replies";exit 1; }
awk -v dir="$tmp/answers/" -v ids="$tmp/ids" -v count="$passed" '
  BEGIN { if ((getline row<ids)<=0) exit 1; split(row,fields); file=dir fields[1] }
  $0=="." {
      printf "%s","" >>file; close(file); n++
      if ((getline row<ids)>0) {split(row,fields); file=dir fields[1]} else file=""
      next
  }
  file=="" {exit 1}
  {print >>file}
  END { if (n!=count || file!="") exit 1 }' "$tmp/out"
while read -r id sortfield; do
  got="$tmp/answers/$id"
  if cmp -s "expected/$id" "$got"; then continue; fi
  [[ $sortfield == 2 ]] || { echo "incorrect $id"; exit 1; }
  sort -s -t, -k2,2nr -C "$got"
  sort "expected/$id" >"$tmp/ref"
  sort "$got" | cmp "$tmp/ref" -
done <"$tmp/ids"
echo "$1 $passed consecutive matches and $rejected clean failures after a valid request"
if [[ ${QUICK:-0} == 0 ]]; then
  damaged=0 accepted=0
  while read -r corrupt key op value measure path; do
    args=("$key" "$op" "$value" "$measure" @ "$path")
    { channel_frame "${first[@]}"; channel_frame "${args[@]}"; channel_frame "${first[@]}"; } >"$tmp/bad"
    status=0
    timeout 10 "$reader" <"$tmp/bad" >"$tmp/out" || status=$?
    if [[ $status == 2 ]] && cmp -s "$tmp/good" "$tmp/out"; then
      ((++damaged))
    elif [[ $corrupt == 0 && $status == 0 ]]; then
      { cat "$tmp/good";/bench/runtime-bin/v47 "${args[@]}";printf '.\n';cat "$tmp/good"; } >"$tmp/ref"
      cmp "$tmp/out" "$tmp/ref"
      ((++accepted))
    else
      echo "$path unexpected $status"; exit 1
    fi
  done <damage/cases
  ((accepted+damaged==612))
  echo "$1 mutations $damaged rejected, $accepted checked between two control answers"
fi
