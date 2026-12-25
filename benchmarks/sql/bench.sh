#!/bin/bash
# One process per ZeroDuck statement, one resident DuckDB CLI. Both see the
# same complete SQL. All result checking happens after the monotonic stop.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
source /scripts/vm/clock.sh
reader=$1 source_mode=$2 design=$3 direction=$4 rounds=$5
duck_threads=${DUCKDB_THREADS:-8}
[[ $duck_threads =~ ^[1-9][0-9]*$ ]] || exit 2
[[ $reader =~ ^[a-zA-Z0-9-]+$ && $rounds =~ ^[0-9]+$ ]]
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp "/binset/$reader" "$tmp/sql"
cp /binset/v47 "$tmp/v47"
list=0
case $design in
  check|pairs|lists)
    engines=(sql duck)
    plan=(10 01)
    [[ $design != lists ]] || list=1 ;;
  cross|cross-lists)
    engines=(sql duck v47)
    plan=(120 201 012 021 210 102)
    [[ $design != cross-lists ]] || list=1 ;;
  change|counts|reached|join-control|join-baseline|compact-control)
    if [[ $design == compact-control ]]; then
      [[ $reader == sql-compact && ( $source_mode == archive || $source_mode == other ) ]]
      cp /binset/sql-buffered "$tmp/base"
    elif [[ $design == join-baseline ]]; then
      [[ $reader == sql-buffered && ( $source_mode == archive || $source_mode == other ) ]]
      cp /binset/sql-bounded "$tmp/base"
    elif [[ $design == join-control ]]; then
      [[ $reader == sql-joins && $source_mode == archive ]]
      cp /binset/sql-release "$tmp/base"
    elif [[ $design != change ]]; then
      [[ $reader == sql-counts && $source_mode == archive ]]
      cp /binset/sql-release "$tmp/base"
      if [[ $design == reached ]]; then
        ONLY="taxi regions lineitem adcount original37 original38"
        [[ $direction == forward ]] || ONLY="original38 original37 adcount lineitem regions taxi"
      fi
    else
      cp /binset/sql-proof "$tmp/base"
    fi
    engines=(sql duck base)
    plan=(120 201 012 021 210 102) ;;
  aggregate|carry)
    # Diagnostic, outside the release campaign. Balance all four engines
    # in every position, including every ordered pair within each round.
    [[ $source_mode == archive && $reader == sql-release ]]
    cp /binset/sql-across "$tmp/across"
    cp /binset/sql-scalar "$tmp/scalar"
    ONLY="taxi regions lineitem"
    [[ $direction == forward ]] || ONLY="lineitem regions taxi"
    engines=(sql duck across scalar)
    plan=(0123 1032 2301 3210 0312 1203 2130 3021
          0231 1320 2013 3102 0321 1230 2103 3012
          0213 1302 2031 3120 0132 1023 2310 3201)
    if [[ $design == carry ]]; then
      # Balance preceding calls across rounds, including the warmup.
      plan=(0123 1032 3201 2310 2130 1203 0321 3012 3102 1320 2031 0213)
    fi ;;
  neutral)
    # Diagnostic only. The two v47 calls differ in NULL treatment. Their
    # answers coincide on this input. Both must match the SQL result.
    [[ $source_mode == paths ]]
    ONLY=report-Q9-100
    engines=(sql duck v47 inclusive)
    plan=(0123 1032 3201 2310 2130 1203 0321 3012 3102 1320 2031 0213) ;;
  *) exit 2 ;;
esac
[[ $design == check && $rounds == 0 || $rounds -gt 0 ]] && ((rounds%${#plan[@]}==0)) || exit 2
case "$source_mode" in
  bound|paths|archive) workload=/scripts/sql/cases.tsv; n=18 ;;
  other)
    source /scripts/vm/alternate_cases.sh
    workload=/scripts/sql/other.tsv
    n=14 ;;
  *) exit 2 ;;
esac
if ((list)); then [[ $source_mode != bound ]] || exit 2; fi
declare -A query answer
cases=()
while IFS=$'\t' read -r item digest statement; do
  [[ $digest =~ ^[0-9a-f]{64}$ && $statement == SELECT*';' ]]
  query[$item]=$statement
  answer[$item]=$digest
  if [[ $direction == forward ]]; then cases+=("$item")
  elif [[ $direction == reverse ]]; then cases=("$item" "${cases[@]}")
  else exit 2; fi
done < "$workload"
[[ ${#cases[@]} == "$n" ]]
if [[ -n ${ONLY:-} ]]; then read -ra cases <<<"$ONLY"; fi
echo "SQL $source_mode $design $direction $rounds | ${engines[*]} | ${plan[*]}" >&2
sha256sum "$tmp/sql" "$tmp/v47" ./duckdb "$workload" >&2
if [[ -e $tmp/base ]]; then sha256sum "$tmp/base" >&2; fi
if [[ -e $tmp/across ]]; then sha256sum "$tmp/across" "$tmp/scalar" >&2; fi
./duckdb --version >&2
clock_start
setup_case() {
  item=$1
  if [[ $source_mode == other ]]; then
    alternate_setup "$item"
  else
    scan_setup "$item"
  fi
  if [[ $design == neutral ]]; then
    [[ $item == report-Q9-100 && ${args[1]} == nn && ${args[2]} == 0 ]]
    with_nulls=("${args[@]}")
    with_nulls[2]='0|nu0'
  fi
  printf -v paths "'%s'," "${files[@]}"
  relation="read_parquet([${paths%,}])"
  case $source_mode in
    bound) sql=${query[$item]} ;;
    paths|other) sql=${query[$item]/ FROM t/ FROM $relation} ;;
    archive) ;; # Identical original SQL on both engines
  esac
  if [[ -z ${seen[$item]:-} ]]; then
    seen[$item]=1
    printf 'text %s ' "$item" >&2
    printf %s "$sql" | sha256sum >&2
  fi
}
declare -A seen
db_start() {
  coproc DB { exec stdbuf -oL -eL ./duckdb -batch -bail -csv -noheader -nullvalue NULL 2>&1; }
  input=${DB[1]} output=${DB[0]} pid=$DB_PID
  printf "SET threads=%s; SELECT current_setting('threads');\n" "$duck_threads" >&"$input"
  IFS= read -r -t 90 line <&"$output"
  [[ $line == "$duck_threads" ]]
  if [[ $source_mode == bound ]]; then
    printf 'CREATE TEMP VIEW t AS SELECT * FROM %s;\n.print READY\n' "$relation" >&"$input"
    IFS= read -r -t 90 line <&"$output"
    [[ $line == READY ]]
  fi
}
db_stop() {
  printf '.quit\n' >&"$input"
  wait "$pid"
}
measure() {
  local start took found
  # Empty the destination outside timing so a missing write cannot reuse
  # the previous engine's output. All suite digests are nonempty.
  : >"$tmp/actual"
  clock_now
  start=$stamp
  case $engine in
    sql|base|across|scalar) "$tmp/$engine" --sql "$sql" '' '' "${files[@]}" >"$tmp/actual" ;;
    duck)
      printf '.once %s/actual\n%s\n.print DONE\n' "$tmp" "$sql" >&"$input"
      IFS= read -r -t 180 line <&"$output"
      [[ $line == DONE ]] || { echo "CLI error on $item: $line" >&2; exit 1; } ;;
    v47) "$tmp/v47" "${args[@]}" >"$tmp/actual" ;;
    inclusive) "$tmp/v47" "${with_nulls[@]}" >"$tmp/actual" ;;
  esac
  clock_now
  took=$((stamp-start))
  ((took>0))
  if ((rank_field)); then canonicalize_rank "$tmp/actual"; fi
  if [[ ! -f $tmp/expected-$item ]]; then
    found=$(sha256sum <"$tmp/actual")
    [[ ${found%% *} == "${answer[$item]}" ]] ||
      { echo "Digest mismatch $item $engine $found" >&2; exit 1; }
    cp "$tmp/actual" "$tmp/expected-$item"
    echo "answer $item ${found%% *}" >&2
  else
    cmp -s "$tmp/expected-$item" "$tmp/actual" ||
      { echo "Result mismatch $item $engine $(sha256sum <"$tmp/actual")" >&2; exit 1; }
  fi
  echo "$item,$pass,$seat,$engine,$took"
}
rotate() {
  local pass seat engine order
  for ((pass=0;pass<=rounds;++pass)); do
    order=0123
    if ((pass)); then order=${plan[(pass-1)%${#plan[@]}]}; fi
    for ((seat=0;seat<${#engines[@]};++seat)); do
      engine=${engines[${order:seat:1}]}
      if ((list)); then
        for name in "${cases[@]}"; do setup_case "$name"; measure; done
      else
        measure
      fi
    done
  done
}
echo case,round,position,engine,us
if ((list)); then
  db_start
  rotate
  db_stop
else
  for name in "${cases[@]}"; do
    setup_case "$name"
    db_start
    rotate
    db_stop
  done
fi
clock_stop
echo "verified ${#cases[@]} statements" >&2
