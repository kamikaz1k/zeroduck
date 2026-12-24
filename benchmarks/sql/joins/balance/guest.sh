#!/bin/bash
# Run serially inside the data guest. An untimed first pass provides the answer.
set -euo pipefail
export HOME=/tmp LC_ALL=C
d=$1 mode=$2 width=$3 rounds=$4 direction=$5
root=/scripts/sql/joins
source "$root/inputs.sh"
[[ $width == 8 || $width == 4 ]]
[[ $direction == forward || $direction == reverse ]]
[[ $mode == profile || $mode == plain || $mode == helpers || $mode == layout || $mode == usage ]]
[[ $rounds =~ ^[1-9][0-9]*$ && $((rounds%4)) == 0 ]]
cd /store/parquet
{
  printf "balance %s %s %s %s\n" "$mode" "$width" "$rounds" "$direction"
  ./duckdb --version
  sha256sum ./duckdb "$d/measure" "$root/balance/measure.c" "$root/cases.tsv" "$d/holdout.tsv" \
    "$d/fixtures.sha256" "$d/inputs.log" "$d/readers.txt" | awk '{print $1}'
} >&2
(
  cd "$d"
  awk '{print $1"  "$2}' readers.txt | sha256sum -c --quiet
  sha256sum -c fixtures.sha256 --quiet
)
if [[ $mode == usage ]]; then
  [[ $width == 8 ]]
  (cd "$d/usage"; awk '{print $1"  "$2}' readers.txt | sha256sum -c --quiet; sha256sum readers.txt | cut -d' ' -f1 >&2)
fi
declare -A answers
while read -r key answer; do answers[$key]=$answer; done < <(cat "$root/answers.txt" "$root/holdout-answers.txt")
{
  cat "$root/cases.tsv"
  grep -E '^(supplier-total-gap|random-key-dense|random-key-gap|supplier-key-dense)[[:space:]]' "$d/holdout.tsv"
} > "$d/trials.tsv"
count=22
if [[ $mode == layout ]]; then
  cp "$d/layout.tsv" "$d/trials.tsv"
  while read -r key answer; do answers[$key]=$answer; done < "$d/layout-answers.txt"
  count=$(wc -l < "$d/layout.tsv")
fi
if [[ $direction == forward ]]; then
  cp "$d/trials.tsv" "$d/order.tsv"
else
  tac "$d/trials.tsv" > "$d/order.tsv"
fi
echo case,round,seat,engine,wall_ns,cpu_ns,measured_ns,parent_ns,switches,hz,first_tick,spread_tick,tail_tick,task_ns,queue_ns
checked=0
while IFS=$'\t' read -r label kind build sql; do
  if [[ $mode == layout ]]; then
    IFS=, read -ra list <<< "$kind"
    files=()
    for part in "${list[@]}"; do
      [[ $part =~ ^sf(1|10)-[0-9]$ ]]
      files+=("$d/$part.parquet")
    done
    dimension="$d/$build.parquet"
  else
    join_input_files "$d" "$kind" "$build"
  fi
  [[ $sql == SELECT*';' ]]
  digest=$(printf %s "$sql" | sha256sum)
  extra=
  if [[ $mode == usage ]]; then
    extra=/usage
    sub="$d/usage"
    taskset -c 0-7 "$d/measure" "$sub" plain "$direction" 8 "$rounds" \
      "$label" "$sql" "$dimension" "${files[@]}" > "$sub/rows" 2> "$sub/resource"
    # A waited child contributes a Linux ARM64 rusage with 18 64-bit
    # fields. Check the RSS field to reject an unwritten record. A
    # late child can have zero CPU at Linux rusage resolution. Keep it
    # in the distribution and reconcile every child with total CPU.
    [[ $(wc -c < "$sub/resource") == $((144*8*3*(rounds+1))) ]]
    od -An -tu8 -w144 -v "$sub/resource" | awk '
      NF != 18 || $5 <= 0 { exit 2 }
      { print (($1+$3)*1000000+$2+$4)*1000, $17+$18 }' OFMT='%.0f' > "$sub/children"
    awk -F, -v file="$sub/children" '
      BEGIN { OFS="," }
      $4!="duck" {
        total=0
        for (i=1;i<=8;i++) {
          if ((getline raw < file)!=1 || split(raw,t," ")!=2 || t[1]<0) exit 2
          total+=t[1]
          $14=$14 (i==1?"":"|") t[1]
        }
        # Independent Linux waits can disagree slightly. Store the
        # signed residual, never clamp it or call it parent CPU.
        $8=sprintf("%.0f",$6-total)
      }
      {print}
      END {if ((getline raw < file)!=0) exit 2}' "$sub/rows"
  else
    taskset -c "0-$((width-1))" "$d/measure" "$d" "$mode" "$direction" "$width" "$rounds" \
       "$label" "$sql" "$dimension" "${files[@]}"
  fi
  expected=$(sha256sum < "$d$extra/want")
  [[ ${expected%% *} == "${answers[$label]}" ]]
  echo verified "$label" "${#files[@]}" "${digest%% *}" "${expected%% *}" >&2
  ((++checked))
done < "$d/order.tsv"
[[ $checked == "$count" ]]
echo "complete $checked" >&2
