#!/bin/bash
# Prove when a dictionary can be reused and when it must be discarded.
set -euo pipefail
export LC_ALL=C HOME=/tmp
source /scripts/vm/scan_cases.sh
source /scripts/vm/dictionary_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
dir=/tmp/holdout/dictionaries
mkdir -p "$dir"
cp /inputs/dictionaries/* "$dir/"
(cd "$dir" && sha256sum -c --quiet /inputs/dictionaries.sha256)
readers=("$@")
if ! (($#)); then readers=(v47 id-full id-once id-small id-other); fi
for exe in "${readers[@]}" id-build id-reuse id-foreign; do
  cp "/binset/$exe" "$tmp/"
done
sha256sum ./duckdb "$tmp"/* "$dir/expected"
while read -r shape entries chunks pages groups complete top composite <&3; do
  for op in all d c; do
    dictionary_setup "dictionary-$shape-$op"
    case $op in
      all) hash=$complete ;;
      d) hash=$top ;;
      c) hash=$composite ;;
    esac
    echo "DuckDB $shape $op" >&2
    ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/oracle"
    if [[ $op == all ]]; then [[ $(wc -l <"$tmp/oracle") == "$groups" ]]; fi
    canonicalize_rank "$tmp/oracle"
    [[ $(sha256sum <"$tmp/oracle" | cut -c1-64) == "$hash" ]]
    mode=${args[6]#+}
    [[ $mode == '#d' || $mode == '#d10' || $mode == '#c10' ]]
    for sched in '' + '^'; do
      args[6]="$sched$mode"
      check=("${readers[@]}" id-foreign)
      # For mixed definition pages some fully defined pages may exist.
      # Never assume which order a parallel helper sees them in.
      if [[ $op != all && ( $shape == pages || $shape == chunks || $shape == one ||
           $shape == limit || $shape == over || $shape == nulls ) ]]; then
        check+=(id-build id-reuse)
      fi
      for exe in "${check[@]}"; do
        echo "$exe $shape $sched$mode" >&2
        code=0
        timeout 60 "$tmp/$exe" "${args[@]}" >"$tmp/out" || code=$?
        if [[ $exe == id-build && $shape != over && $shape != nulls ]] ||
           [[ $exe == id-reuse && ( $shape == pages || $shape == limit ) ]]; then
          [[ $code == 2 && ! -s $tmp/out ]] || { echo "$shape $op detector $exe returned $code"; exit 1; }
        else
          [[ $code == 0 ]] || { echo "$shape $op $exe returned $code"; exit 1; }
          canonicalize_rank "$tmp/out"
          cmp "$tmp/oracle" "$tmp/out"
        fi
      done
    done
    echo "$shape $op $entries dictionary entries, $chunks chunks, $pages pages, $groups groups matched three schedules $hash"
  done
done 3<"$dir/expected"
