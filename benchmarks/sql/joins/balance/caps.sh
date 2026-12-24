#!/bin/bash
set -euo pipefail
export HOME=/tmp LC_ALL=C
d=$1 direction=$2
root=/scripts/sql/joins
source "$root/inputs.sh"
[[ $direction == forward || $direction == reverse ]]
cd /store/parquet
{
  echo "balance caps 8 12 $direction"
  ./duckdb --version
  sha256sum ./duckdb "$d/measure-caps" "$root/balance/"{measure,caps}.c "$d/caps.tsv" "$d/first.csv" \
    "$d/fixtures.sha256" "$d/inputs.log" "$d/readers.txt" "$d/caps-reader.txt" | awk '{print $1}'
} >&2
(
  cd "$d"
  awk '{print $1"  "$2}' readers.txt caps-reader.txt | sha256sum -c --quiet
  sha256sum -c fixtures.sha256 --quiet
)
declare -A answers
while read -r key answer; do answers[$key]=$answer; done < <(cat "$root/answers.txt" "$root/holdout-answers.txt")
answers[ordered-key-dense]=${answers[random-key-dense]}
answers[random-key-limit]=$(sha256sum "$d/first.csv" | cut -d' ' -f1)
if [[ $direction == forward ]]; then
  cp "$d/caps.tsv" "$d/order.tsv"
else
  tac "$d/caps.tsv" > "$d/order.tsv"
fi
echo case,round,seat,engine,wall_ns,cpu_ns,measured_ns,parent_ns,switches,hz,first_tick,spread_tick,tail_tick,task_ns,queue_ns
checked=0
while IFS=$'\t' read -r label kind build sql; do
  join_input_files "$d" "$kind" "$build"
  digest=$(printf %s "$sql" | sha256sum)
  taskset -c 0-7 "$d/measure-caps" "$d" "$direction" "$label" "$sql" "$dimension" "${files[@]}"
  actual=$(sha256sum < "$d/want")
  [[ ${actual%% *} == "${answers[$label]}" ]]
  echo verified "$label" "${#files[@]}" "${digest%% *}" "${actual%% *}" >&2
  ((++checked))
done < "$d/order.tsv"
[[ $checked == 7 ]]
echo "complete $checked" >&2
