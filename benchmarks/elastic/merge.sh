#!/bin/bash
# Final merge runs on the coordinator CPU. The bounded research profile
# uses /dev/shm so that the persistent VM's root does not grow with spills.
set -eu
d=$(mktemp -d /dev/shm/zd-merge.XXXXXXXX)
trap 'rm -rf -- "$d"' EXIT
cd "$d"
export HOME="$d" TMPDIR="$d"
if [[ $1 == zero ]]; then
    /inputs/remote/gather --sql "$2" "$3" "$4" "$d" 1
else
    [[ $1 == duckdb && $2 == /store/parquet/duckdb ]] || exit 2
    shift
    "$@"
fi
