#!/bin/bash
# Invoked inside an offline Linux ARM64 guest in a fresh working directory.
set -euo pipefail
export LC_ALL=C
case "${1:-}" in
    capture) exec ./ingest64 <"$2/inputs" >"$2/actual.capture" ;;
    backfill)
        for part in "$2"/*.parquet; do
            ./backfill64 --sql 'SELECT l_partkey,count(*) FROM t GROUP BY l_partkey;' '1,' '' "$part" >"${part%.*}.actual"
        done
        exit ;;
esac
for dataset in sf1 wide; do
    for kind in capture backfill; do
        ./meter "$dataset-$kind" bash "$0" "$kind" "$dataset"
        if [[ $kind == capture ]]; then
            cmp "$dataset/actual.capture" "$dataset/capture.want"
        else
            for part in "$dataset"/*.parquet; do
                cmp "${part%.*}.actual" "${part%.*}.want"
            done
        fi
    done
done
