#!/bin/bash
# Fixed argv, variable files. Check every response and the resident address space.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp -R /inputs/session-data "$tmp/data"
(cd "$tmp/data" && sha256sum -c --quiet /inputs/session-data.sha256)
readers=(session-{fresh,keys,drop,slots,poison,limit,hit,decline,mixed,failed,race})
for name in "${readers[@]}"; do cp "/binset/$name" "$tmp"; done
sha256sum "$tmp"/session-* ./duckdb
files=("$tmp/live/"{0..7}.parquet)
mkdir "$tmp/data/broken"
cp "$tmp/data/a/"*.parquet "$tmp/data/broken/"
head -c 512 "$tmp/data/a/7.parquet" >"$tmp/data/broken/7.parquet"

new_call() {
  ln -snf "$tmp/data/$1" "$tmp/live"
  printf . >&"$inp"
}
answers() {
  local row=''
  while IFS= read -r -t 40 -u "$out" row; do
    [[ $row == . ]] && return 0
    printf '%s\n' "$row"
  done
  if [[ -n $row ]]; then printf '%s' "$row"; fi
  return 1
}
finish() {
  local expected=$1 code=0
  exec {inp}>&-
  wait "$proc" || code=$?
  exec {out}<&-
  [[ $code == "$expected" ]] || { echo "$exe expected $expected, got $code"; exit 1; }
}
run_change() {
  local exe=$1 how=$2 stop=$3 previous= snap size resident high=0 times=0
  local -a cmd=("${prefix[@]}" "$measure" "$how$mode" "${files[@]}")
  echo "Testing $test $how $exe $stop" >&2
  coproc READER { exec "$tmp/$exe" "${cmd[@]}"; }
  local proc=$READER_PID inp out
  exec {inp}>&"${READER[1]}" {out}<&"${READER[0]}"
  # Close the original writer too. The last reference is what signals EOF.
  local writer=${READER[1]} reader=${READER[0]}
  exec {writer}>&- {reader}<&-
  for generation in a b b a a b a; do
    new_call "$generation"
    answers >"$tmp/current" || { echo "missing completion for $test $exe $stop"; exit 1; }
    if ((field>0)); then sort -C -s -t, -k"$field,${field}nr" "$tmp/current";fi
    sort "$tmp/current" | cmp "$tmp/$generation-ref" -
    # These are the persistent process's mappings after the query exited.
    if grep -qF '.parquet' "/proc/$proc/maps"; then echo "retained input"; exit 1; fi
    if ((times==0)); then
      cat "/proc/$proc/maps" >"$tmp/maps"
    else
      cat "/proc/$proc/maps" | cmp "$tmp/maps" -
    fi
    snap=$(awk '/^[0-9a-f]+-/{n++} END{print n}' "/proc/$proc/maps")
    read -r size resident _ <"/proc/$proc/statm"
    [[ -z $previous || $previous == "$snap/$size" ]] ||
      { echo "address space grew $previous to $snap/$size"; exit 1; }
    previous=$snap/$size
    ((resident>high)) && high=$resident
    ((++times))
  done
  case $stop in
    eof) finish 0 ;;
    bad) new_call broken ;;
    token) printf 'x' >&"$inp" ;;
  esac
  if [[ $stop != eof ]]; then
    if answers >"$tmp/last"; then echo 'unexpected completion'; exit 1; fi
    [[ ! -s "$tmp/last" ]]
    finish 2
  fi
  echo "$test $how $exe $times matched, $stop, maps/pages $previous, peak retained $high pages"
}
for test in distinct count pairs multi; do
  field=0
  case "$test" in
    distinct) prefix=(s starts_with :); measure=%; mode=@; select='count(DISTINCT s)'; tail= ;;
    count) prefix=(--by s s starts_with :); measure='*'; mode='#'; select="'0x'||hex(s),count(*)"; tail='GROUP BY s';field=2 ;;
    pairs) prefix=(--by s s starts_with :); measure=n; mode='#d'; select="'0x'||hex(s),count(DISTINCT n)"; tail='GROUP BY s';field=2 ;;
    multi) prefix=(--by s s starts_with :); measure=n; mode='#c1'
      select="coalesce(n::VARCHAR,'NULL'),'0x'||hex(s),count(*)"; tail='GROUP BY s,n ORDER BY 3 DESC LIMIT 1';field=3 ;;
  esac
  for rev in a b; do
    ./duckdb -batch -bail -noheader -csv -c "SET threads=8; SELECT $select
      FROM read_parquet('$tmp/data/$rev/*.parquet') WHERE s IS NOT NULL $tail" | sort >"$tmp/$rev-ref"
  done
  if cmp -s "$tmp/a-ref" "$tmp/b-ref"; then echo "generations indistinguishable"; exit 1; fi
  # All retained readers must support replacement on the same open process.
  for sched in + '^'; do
    run_change session-keys "$sched" bad
    run_change session-poison "$sched" eof
    run_change session-slots "$sched" token
  done
  run_change session-fresh + eof
  run_change session-drop + eof
  run_change session-mixed + eof
  run_change session-failed + eof
  run_change session-race + eof
  run_change session-decline '' eof
  # A late launch can legitimately cancel the private arena. Check that
  # the retained path is reachable on a fast, file-scheduled launch.
  run_change session-hit + eof
done

# No request means no query. Directory overflow must be fatal.
for name in session-fresh session-keys session-slots; do
  "$tmp/$name" bad argv </dev/null >"$tmp/out"
  [[ ! -s "$tmp/out" ]]
done
status=0
printf '..' | timeout 30 "$tmp/session-limit" s starts_with : % +@ "${files[@]}" >"$tmp/out" || status=$?
[[ $status == 2 && ! -s "$tmp/out" ]]
echo "Empty sessions and mapping limit passed"
