#!/bin/bash
# Source after the guest clock and before starting the case rotations.
# Independent programs write to separate files so their times cannot mix.
cp /binset/fixed-work "$tmp/fixed-work"
sha256sum "$tmp/fixed-work" >&2
echo 'fixed,case,round,position,engine,point,slot,start_s,start_ns,cpu_start_s,cpu_start_ns,cpu_stop_s,cpu_stop_ns,stop_s,stop_ns,sum' >&2
fixed_sample() {
  local i slot=0
  local -a jobs row
  for ((i=1;i<=8;i++)); do
    "$tmp/fixed-work" >"$tmp/tick-$i" &
    jobs+=("$!")
  done
  for i in "${jobs[@]}"; do wait "$i"; done
  while read -ra row; do
    ((${#row[@]}==9))
    ((++slot))
    [[ ${row[8]} == $((4194304 * 4194305 / 2)) ]]
    printf 'fixed,%s,%s,%s,%s,%s,%s' "$item" "$pass" "$seat" "$engine" "$1" "$slot" >&2
    printf ',%s' "${row[@]}" >&2
    printf '\n' >&2
  done < <(od -An -tu8 -w72 -v "$tmp"/tick-?)
  ((slot==8))
}
