#!/bin/bash
# Private timestamps from the diagnostic binary. No calls enter the release panels.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
source /scripts/vm/alternate_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
reader=${TRACE_READER:-worker-phases}
bytes=96
header=case,round,worker,launch,spawn,ready,done,reduce_start,bytes,partitions,reduce_end,finish,hz,last_open,opens
case $reader in
  worker-phases) ;;
  helper-phases|helpers-trace-off|helpers-trace-soon|helpers-trace-burst)
    bytes=256
    header+=,claimed,kept,first_kept,own_pages,join_start,join_ticks,checks,launched
    for j in 1 2 3; do header+=,start$j,ticks$j,pages$j,count$j; done ;;
  *) exit 2 ;;
esac
cp "/binset/$reader" /binset/v47 "$tmp/"
sha256sum ./duckdb "$tmp"/* >&2
echo "$header"
for item in ${CASES:-phrases100 top100 report-Q9-100 report-Q11-100 report-Q14-100 report-Q15-100 users100 pairs-taxi pairs-refresh pairs-quantity}; do
  if [[ $item == check-* ]]; then
    [[ $bytes == 96 ]]
    alternate_setup "$item"
    mode=$((${#args[@]}-${#files[@]}-1))
    [[ ${args[mode]} == +* && ${#files[@]} == 8 ]]
    schedule=${SCHEDULE:-+}
    [[ $schedule == + || $schedule == '^' ]]
    args[mode]="$schedule${args[mode]:1}"
    if [[ ${FILE_REVERSE:-0} == 1 ]]; then
      for ((i=0;i<${#files[@]};i++)); do
        [[ ${args[mode+i+1]} == "${files[i]}" ]]
        args[mode+i+1]=${files[-i-1]}
      done
    fi
    echo "schedule $item $schedule ${args[mode+1]} ${args[-1]}" >&2
  else
    scan_setup "$item"
  fi
  if ((bytes==256)); then
    # Helpers serve masked frequency scans only. Each input is unique.
    [[ ${args[0]} == --by && ${args[2]} == --and ]]
    printf -v inputs "'%s'," "${files[@]}"
    groups=$(./duckdb -batch -bail -csv -noheader -c "SELECT sum(num_row_groups)
      FROM parquet_file_metadata([${inputs%,}])")
    if [[ ${REVERSE:-0} == 1 ]]; then
      off=$((${#args[@]}-${#files[@]}))
      for ((i=0;i<${#files[@]};i++)); do
        [[ ${args[off+i]} == "${files[i]}" ]]
        args[off+i]=${files[-i-1]}
      done
    fi
    echo "groups $item ${#files[@]} $groups ${REVERSE:-0}" >&2
  fi
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/oracle"
  "$tmp/v47" "${args[@]}" >"$tmp/base"
  if ((rank_field)); then canonicalize_rank "$tmp/oracle"; canonicalize_rank "$tmp/base"; fi
  cmp "$tmp/oracle" "$tmp/base"
  echo "$item $(sha256sum <"$tmp/base")" >&2
  for ((r=0;r<=${ROUNDS:-8};r++)); do
    timeout 150 "$tmp/$reader" "${args[@]}" >"$tmp/out" 2>"$tmp/phases"
    if ((rank_field)); then canonicalize_rank "$tmp/out"; fi
    cmp "$tmp/oracle" "$tmp/out"
    size=$(wc -c <"$tmp/phases")
    ((size>0 && size<=8*bytes && size%bytes==0)) || { echo "Invalid trace size $size for $item" >&2; exit 1; }
    od -An -tu8 -w"$bytes" -v "$tmp/phases" | awk -v key="$item" -v r="$r" -v n="$((bytes/8))" '{
      if (NF!=n) exit 1
      printf "%s,%d,%d", key,r,NR-1
      for(i=1;i<=n;i++) printf ",%s",$i
      printf "\n"
    }'
  done
done
