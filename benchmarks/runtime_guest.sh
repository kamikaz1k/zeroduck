#!/bin/bash
# Timing takes place inside the guest, with both engines reading the same paths.
set -euo pipefail
export LC_ALL=C HOME=/tmp
where=$1 block=$2 action=${3:-time}
cd /tmp/"$where"
[[ $(nproc) == 8 ]]
source /scripts/runtime_cases.sh
# Extra samples, taken separately from the clocked process runs.
memory() {
  local engine=$1
  shift
  "$@" >/tmp/actual &
  local parent=$! peak=0 anon=0 count=0 maxprocs=0
  while [[ -r /proc/$parent/status ]]; do
    local private total p
    # The Apple kernel omits /proc/PID/task/TID/children. Use PPIDs on both.
    if ! snapshot=$(awk -v parent="$parent" -f /scripts/runtime_pss.awk /proc/[0-9]*/stat 2>/tmp/pss.err); then
      # A process can exit after the kernel opened its smaps file.
      if grep -Fq 'No such process' /tmp/pss.err; then continue; fi
      cat /tmp/pss.err >&2
      exit 1
    fi
    read -r total private p <<<"$snapshot"
    if ((total>peak)); then peak=$total; fi
    if ((private>anon)); then anon=$private; fi
    if ((p>maxprocs)); then maxprocs=$p; fi
    count=$((count+1))
    sleep .001
  done
  wait "$parent"
  cmp /tmp/ref /tmp/actual
  ((peak>0))
  if [[ $engine == zero ]]; then ((maxprocs>1)); fi
  echo "$name,$threads,$engine,$peak,$anon,$maxprocs,$count"
}
cases=(raw:8 url:8 title:8 taxi:8 url-group:8 title-group:8 Q37:8 Q38:8 raw:1 url:1 taxi:1)
if [[ $where == host ]]; then cases+=(original37:8 original38:8); fi
if [[ $action == probe ]]; then cases=(Q37:8 Q38:8 url:1 taxi:8 url-group:8); fi
if [[ $action == memory ]]; then
  echo case,threads,engine,peak_pss_kib,peak_anon_pss_kib,processes,samples
else
  echo case,threads,engine,round,us
fi
for ((i=0; i<${#cases[@]}; i++)); do
  j=$i
  if ((block%2==0)); then j=$((${#cases[@]}-1-i)); fi
  which=${cases[j]}
  setup "${which%:*}" "${which#*:}"
  /tmp/table "${args[@]}" >/tmp/ref
  digest=$(sort /tmp/ref | sha256sum | cut -d' ' -f1)
  echo "$name,$threads,$digest" >&2
  case $name in
    *37) [[ $digest == df92e90d7f09138e0d272f4718ab6539e4dd20341a999c9bfe9de0c3e8a07313 ]] ;;
    *38) [[ $digest == b5d8ec05f7bb0312a91da7ac13ba724e2d62595be8c14076d9c6129c18b04b00 ]] ;;
  esac
  if [[ $action == memory ]]; then
    if [[ $threads == 8 ]]; then
      memory zero /tmp/table "${args[@]}"
      memory duck /tmp/duckdb -batch -bail -csv -noheader -c "SET threads=$threads; $sql"
    fi
    continue
  fi
  coproc DB { stdbuf -oL -eL /tmp/duckdb -batch -bail -csv -noheader 2>&1; }
  pid=$DB_PID input=${DB[1]} output=${DB[0]}
  printf "SET threads=%s;\nSELECT current_setting('threads');\n" "$threads" >&"$input"
  read -r -t 30 line <&"$output"
  [[ $line == "$threads" ]]
  for ((r=0; r<=${ROUNDS:-4}; r++)); do
    order=(zero duck)
    if (((block+r)%2)); then order=(duck zero); fi
    for engine in "${order[@]}"; do
      if [[ $engine == duck ]]; then
        start=$EPOCHREALTIME
        printf '.once /tmp/actual\n%s\n.print DONE\n' "$sql" >&"$input"
        read -r -t 90 line <&"$output"
        end=$EPOCHREALTIME
        [[ $line == DONE ]] || { echo "$line" >&2; exit 1; }
      else
        start=$EPOCHREALTIME
        /tmp/table "${args[@]}" >/tmp/actual
        end=$EPOCHREALTIME
      fi
      cmp /tmp/ref /tmp/actual
      echo "$name,$threads,$engine,$r,$((10#${end/./}-10#${start/./}))"
    done
  done
  printf '.quit\n' >&"$input"
  wait "$pid"
done
