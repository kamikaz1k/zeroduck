#!/bin/bash
# Check every rendered byte, both transfer routes, two command positions and tails.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /inputs/window/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/window.sha256)
readers=(v47 window-{short,medium,full} "$@")
detectors=(window-{narrow,long,small,wide})
for exe in "${readers[@]}" "${detectors[@]}" window-lost; do
  cp "/binset/$exe" "$tmp/"
  sha256sum "$tmp/$exe"
done
sha256sum ./duckdb "$tmp/expected"
ok=0; stops=0; lost=0
run_window() {
  local exe=$1 mode=$2
  shift 2
  status=0
  timeout 40 "$tmp/$exe" --by k k ne : '*' "$mode" "$@" >"$tmp/out" || status=$?
}
stopped() {
  [[ $status == 2 && ! -s $tmp/out ]] || { echo "$name $exe unexpected output or status $status" >&2; exit 1; }
  stops=$((stops+1))
}
equal() {
  [[ $status == 0 ]]
  cmp "$tmp/ref" "$tmp/out"
  ok=$((ok+1))
}
while read -r name width digest <&3; do
  file="$tmp/$name.parquet"
  ./duckdb -batch -bail -csv -noheader -c "SELECT '0x'||hex(k),count(*) FROM read_parquet('$file') GROUP BY k" >"$tmp/ref"
  [[ $(sha256sum <"$tmp/ref"|cut -c1-64) == "$digest" ]]
  for exe in "${readers[@]}"; do
    for sched in '' + '^'; do
      echo "$name $exe $sched" >&2
      run_window "$exe" "$sched#" "$file"
      equal
    done
  done
  if ((width)); then
    for exe in "${detectors[@]}"; do
      echo "$name $exe $width" >&2
      run_window "$exe" '#' "$file"
      limit=16
      if [[ $exe == window-small || $exe == window-wide ]]; then limit=31; fi
      narrow=0
      if [[ $exe == window-narrow || $exe == window-small ]]; then narrow=1; fi
      if ((width>0 && ((width<=limit)==narrow))); then stopped; else equal; fi
    done
  fi
  if [[ $name == pair-17-17 ]]; then
    run_window window-lost '#' "$file"
    [[ $status == 0 ]]
    if cmp -s "$tmp/ref" "$tmp/out"; then echo 'missed a lost tail' >&2; exit 1; fi
    lost=$((lost+1))
  fi
  echo "$name matched $digest"
done 3<"$tmp/expected"
bad=("$tmp"/bad-*.parquet)
[[ ${#bad[@]} == 36 && $lost == 1 ]]
for file in "${bad[@]}"; do
  name=${file##*/}
  for exe in "${readers[@]}"; do
    for sched in + '^'; do
      run_window "$exe" "$sched#" "$tmp/pair-17-17.parquet" "$file"
      stopped
    done
  done
done
echo "$ok complete outputs, $stops checked exits and $lost caught tail loss"
