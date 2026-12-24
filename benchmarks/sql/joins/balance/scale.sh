#!/bin/bash
# Rotate through twelve settings per round. One client for scaling,
# or two clients running simultaneous pairs of requests for a burst.
set -euo pipefail
export HOME=/tmp LC_ALL=C
d=$1 direction=$2 mode=${3:-scale}
[[ $mode == scale || $mode == burst ]]
widths=1,4,8
if [[ $mode == burst ]]; then widths=shared8,shared4,split4; fi
root=/scripts/sql/joins
source "$root/inputs.sh"
[[ $direction == forward || $direction == reverse ]]
cd /store/parquet
{
  echo "balance $mode $widths 6 $direction"
  ./duckdb --version
  sha256sum ./duckdb "$d/measure-$mode" "$root/balance/"{measure,"$mode"}.c "$root/cases.tsv" "$d/holdout.tsv" \
    "$d/fixtures.sha256" "$d/inputs.log" "$d/readers.txt" "$d/scale-readers.txt" | awk '{print $1}'
} >&2
(
  cd "$d"
  awk '{print $1"  "$2}' readers.txt scale-readers.txt | sha256sum -c --quiet
  sha256sum -c fixtures.sha256 --quiet
)
declare -A answers
while read -r key answer; do answers[$key]=$answer; done < <(cat "$root/answers.txt" "$root/holdout-answers.txt")
if [[ $mode == scale ]]; then
  {
    cat "$root/cases.tsv"
    grep -E '^(supplier-total-gap|random-key-dense|random-key-gap|supplier-key-dense)[[:space:]]' "$d/holdout.tsv"
  } > "$d/trials.tsv"
  count=22
  echo width,case,round,seat,engine,wall_ns,cpu_ns,measured_ns,parent_ns,switches,hz,first_tick,spread_tick,tail_tick,task_ns,queue_ns
else
  grep -E '^(taxi-multi|lineitem-groups|clickbench|supplier10)[[:space:]]' "$root/cases.tsv" > "$d/trials.tsv"
  count=4
  echo case,round,seat,engine,pool,lane,start_ns,finish_ns,q1_ns,q2_ns,cpu1_ns,cpu2_ns
fi
if [[ $direction == forward ]]; then
  cp "$d/trials.tsv" "$d/order.tsv"
else
  tac "$d/trials.tsv" > "$d/order.tsv"
fi
checked=0
while IFS=$'\t' read -r label kind build sql; do
  join_input_files "$d" "$kind" "$build"
  [[ $sql == SELECT*';' ]]
  digest=$(printf %s "$sql" | sha256sum)
  taskset -c 0-7 "$d/measure-$mode" "$d" "$direction" "$label" "$sql" "$dimension" "${files[@]}"
  expected=$(sha256sum < "$d/want")
  [[ ${expected%% *} == "${answers[$label]}" ]]
  echo verified "$label" "${#files[@]}" "${digest%% *}" "${expected%% *}" >&2
  ((++checked))
done < "$d/order.tsv"
[[ $checked == "$count" ]]
echo "complete $checked" >&2
