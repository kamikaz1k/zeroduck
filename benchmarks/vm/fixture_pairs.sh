#!/bin/bash
# Run the grouped cases and all rejected option combinations on a packed trial.
set -euo pipefail
export LC_ALL=C
cd /bench/query-tests
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
for exe in "$@"; do
  exe=/bench/runtime-bin/$exe
  sha256sum "$exe"
  passed=0 rejected=0
  while IFS=$'\t' read -r id column op value measure mode paths prefix; do
    if [[ ${WIDE_IDS:-0} == 1 ]]; then
      [[ $paths == wide-id-* ]] || continue
    elif [[ ${COMMANDS:-0} == 1 ]]; then
      case "$paths" in interior-*|pair-in-*|pair-out-*|pair-near-*|pair-bad-*|numeric-*|copy[124].parquet) ;; *) continue ;; esac
    elif [[ ${SUBSTRING:-0} == 1 ]]; then
      [[ $op == contains || $prefix == *' contains '* ]] || continue
    elif [[ ${EXACT:-0} == 1 ]]; then
      [[ $measure == % ]] || continue
    else
      case "$mode" in *'#d'*|*'#c'*) ;; *) continue ;; esac
    fi
    read -ra files <<<"$paths"
    read -ra extra <<<"$prefix"
    status=0
    args=("${extra[@]}" "$column" "$op" "$value" "$measure")
    if [[ $mode != simple ]]; then args+=("$mode"); fi
    timeout 10 "$exe" "${args[@]}" "${files[@]}" >"$scratch/out" || status=$?
    if [[ -f expected/$id ]]; then
      if ((status==0)) && [[ $measure == '*' && $mode == *'#'* ]]; then
        sort -s -C -t, -k2,2nr "$scratch/out"
        cmp <(sort "expected/$id") <(sort "$scratch/out")
      elif ((status!=0)) || ! cmp -s "expected/$id" "$scratch/out"; then
        echo "$id $column $mode status $status"; head -3 "$scratch/out"; head -3 "expected/$id"; exit 1
      fi
      ((passed+=1))
    else
      [[ $status == 2 && ! -s $scratch/out ]] || { echo "$id $column $mode unexpected status $status"; exit 1; }
      ((rejected+=1))
    fi
  done <table-cases
  if [[ ${WIDE_IDS:-0} == 1 ]]; then
    ((passed>=156 && rejected>=280))
  elif [[ ${COMMANDS:-0} == 1 ]]; then
    ((passed>=130 && rejected>=26))
  elif [[ ${SUBSTRING:-0} == 1 ]]; then
    ((passed>=120 && rejected>=1))
  elif [[ ${EXACT:-0} == 1 ]]; then
    ((passed>=259 && rejected>=30))
  else
    ((passed>=40 && rejected>=10))
  fi
  echo "$passed complete matches and $rejected expected rejections"
done
