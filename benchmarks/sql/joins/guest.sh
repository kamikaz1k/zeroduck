#!/bin/bash
# Compare complete statements including SQL parsing, planning and output.
set -euo pipefail
export HOME=/tmp LC_ALL=C
source /scripts/vm/clock.sh
source /scripts/sql/joins/inputs.sh
src=$1 direction=$2 rounds=$3
duck_threads=${DUCKDB_THREADS:-8}
[[ $duck_threads =~ ^[1-9][0-9]*$ ]] || exit 2
[[ $direction == forward || $direction == reverse ]]
[[ $rounds =~ ^[0-9]+$ ]] || exit 2
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp -r "$src/." "$tmp/"
(cd "$tmp"; sha256sum -c fixtures.sha256 --quiet)
chmod +x "$tmp/reader"
suite=/scripts/sql/joins/cases.tsv
answers=/scripts/sql/joins/answers.txt
count=18
case ${4:-cases} in
  cases) ;;
  placements) suite=$tmp/placements.tsv ;;
  holdout) suite=$tmp/holdout.tsv; answers=/scripts/sql/joins/holdout-answers.txt; count=12 ;;
  profile)
    suite=$tmp/profile.tsv
    answers=$tmp/profile-answers.txt
    count=$(wc -l <"$suite")
    (( count > 0 ))
    ;;
  *) exit 2 ;;
esac
echo "SQL joins $direction $rounds" >&2
sha256sum "$tmp/reader" ./duckdb "$suite" "$tmp/fixtures.sha256" >&2
engines=(sql duck)
warm=10
orders=(01 10)
if [[ -e $tmp/base ]]; then
  chmod +x "$tmp/base"
  sha256sum "$tmp/base" >&2
  engines+=(base)
  warm=102
  orders=(012 120 201 021 210 102)
fi
if [[ -e $tmp/decoder ]]; then
  # Three reader layouts and DuckDB, in the same time window. Balance
  # every position and immediate predecessor across round boundaries.
  chmod +x "$tmp/decoder"
  sha256sum "$tmp/decoder" >&2
  engines+=(decoder)
  warm=1023
  orders=(0123 1032 3201 2310 2130 1203 0321 3012 3102 1320 2031 0213)
fi
(( rounds % ${#orders[@]} == 0 )) || exit 2
./duckdb --version >&2
declare -A statement fact dim expected
cases=()
while IFS=$'\t' read -r name kind build sql; do
  [[ $sql == SELECT*';' && -z ${statement[$name]:-} ]]
  statement[$name]=$sql
  fact[$name]=$kind
  dim[$name]=$build
  if [[ $direction == forward ]]; then cases+=("$name"); else cases=("$name" "${cases[@]}"); fi
done <"$suite"
[[ ${#cases[@]} == "$count" ]]
if ((rounds)); then
  while read -r name hash; do expected[$name]=$hash; done <"$answers"
fi
clock_start
echo case,round,position,engine,us
measure() {
  local engine=$1 start duration reader=reader
  if [[ $engine == base || $engine == decoder ]]; then reader=$engine; fi
  : >"$tmp/actual"
  clock_now
  start=$stamp
  if [[ $engine != duck ]]; then
    "$tmp/$reader" --sql "$sql" '' "$dimension" "${files[@]}" >"$tmp/actual" ||
      { echo "ZeroDuck error on $name" >&2; exit 1; }
  else
    printf '.once %s/actual\n%s\n.print DONE\n' "$tmp" "$sql" >&"$input"
    IFS= read -r -t 180 line <&"$output"
    [[ $line == DONE ]] || { echo "CLI error on $name: $line" >&2; exit 1; }
  fi
  clock_now
  duration=$((stamp-start))
  ((duration>0))
  if [[ ! -s $tmp/want ]]; then
    [[ $pass == 0 && $seat == 0 && $engine == duck && -s $tmp/actual ]]
    cp "$tmp/actual" "$tmp/want"
    answer=$(sha256sum <"$tmp/want")
    # The three filter placements must all reproduce their original answer.
    if ((rounds)); then [[ ${answer%% *} == "${expected[${name%%.*}]}" ]]; fi
    echo "answer $name ${answer%% *}" >&2
  else
    cmp "$tmp/actual" "$tmp/want" >&2 ||
      { echo "Answer mismatch on $name $engine" >&2; exit 1; }
  fi
  echo "$name,$pass,$seat,$engine,$duration"
}
for name in "${cases[@]}"; do
  kind=${fact[$name]}
  if [[ ${4:-cases} == profile && $kind == *@* ]]; then
    # File-count sensitivity test. Both engines receive exactly the same
    # prefix, cycling deliberately only when the requested count exceeds it.
    join_input_files "$tmp" "${kind%@*}" "${dim[$name]}"
    total=${kind##*@}
    [[ $total =~ ^[1-9][0-9]?$ ]]
    source_files=("${files[@]}")
    files=()
    for ((i=0;i<total;++i)); do files+=("${source_files[i%${#source_files[@]}]}"); done
  else
    join_input_files "$tmp" "$kind" "${dim[$name]}"
  fi
  sql=${statement[$name]}
  echo "text $name $(printf %s "$sql" | sha256sum)" >&2
  printf -v paths "'%s'," "${files[@]}"
  coproc DB { exec stdbuf -oL -eL ./duckdb -batch -bail -csv -noheader -nullvalue NULL 2>&1; }
  input=${DB[1]} output=${DB[0]} pid=$DB_PID
  printf "SET threads=%s; CREATE TEMP VIEW t AS SELECT * FROM read_parquet([%s]); CREATE TEMP VIEW d AS SELECT * FROM read_parquet('%s'); SELECT current_setting('threads');\n" "$duck_threads" "${paths%,}" "$dimension" >&"$input"
  IFS= read -r -t 90 line <&"$output"
  [[ $line == "$duck_threads" ]] || { echo "Binding error on $name: $line" >&2; exit 1; }
  : > "$tmp/want"
  for ((pass=0;pass<=rounds;++pass)); do
    order=$warm
    if ((pass)); then order=${orders[$(((pass-1) % ${#orders[@]}))]}; fi
    for ((seat=0;seat<${#order};++seat)); do
      index=${order:seat:1}
      measure "${engines[$index]}"
    done
  done
  printf '.quit\n' >&"$input"
  wait "$pid"
done
clock_stop
echo "verified ${#cases[@]} statements" >&2
