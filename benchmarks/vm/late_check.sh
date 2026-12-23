#!/bin/bash
# The first MiB is traversed in every example. Only the larger byte
# group sets reach the other route. The serial path has no inline slots.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /binset/first-{prefix,delayed} "$tmp/"
sha256sum ./duckdb "$tmp"/*
for item in degree-single degree-paired degree-unique degree-common; do
    scan_setup "$item"
    ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/oracle"
    canonicalize_rank "$tmp/oracle"
    mode=$(("${#args[@]}"-"${#files[@]}"-1))
    for schedule in '' + '^'; do
        args[mode]="$schedule#d10"
        for exe in first-prefix first-delayed; do
            code=0
            timeout 90 "$tmp/$exe" "${args[@]}" | cat >"$tmp/actual" || code=$?
            if [[ -z $schedule || ( $item == degree-common && $exe == first-delayed ) ]]; then
                [[ $code == 0 ]]
                canonicalize_rank "$tmp/actual"
                cmp "$tmp/actual" "$tmp/oracle"
                echo "$item $exe ${args[mode]} returned the exact top ten"
            else
                [[ $code == 2 && ! -s $tmp/actual ]]
                echo "$item $exe ${args[mode]} reached the expected path"
            fi
        done
    done
done
