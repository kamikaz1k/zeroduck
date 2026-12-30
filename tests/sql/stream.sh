#!/bin/bash
# Exercise the public CLI with the bundled fixtures, without the SF1 study.
set -euo pipefail
cd "$(dirname "$0")/../.."
export LC_ALL=C
mkdir -p .build
work=$(mktemp -d .build/stream-smoke.XXXXXXXX)
cleanup() {
    local code=$?
    if (( code )) && [[ -f $work/stats ]]; then
        echo 'Last streaming CLI diagnostics:' >&2
        cat "$work/stats" >&2
    fi
    rm -f "$work/rows" "$work/stats"
    rmdir "$work"
    return "$code"
}
trap cleanup EXIT
query='SELECT customer_id,count(*) n FROM t GROUP BY 1 ORDER BY n DESC,1 LIMIT 5'
demo=(./zeroduck --files-from examples/orders.paths)
expect_rejection() {
    local status=0
    "$@" >"$work/rows" 2>"$work/stats" || status=$?
    if [[ $status != 2 || -s "$work/rows" ]]; then
        cat "$work/stats" >&2
        echo "Expected status 2 with no output, got $status" >&2
        exit 1
    fi
}
"${demo[@]}" --stats --scratch-mib 0 \
    -q 'SELECT count(*),count(amount),sum(amount),min(amount),max(amount) FROM t' \
    >"$work/rows" 2>"$work/stats"
printf '100000,94117,-4678,-100,100\n' | cmp - "$work/rows"
printf '2,0,0,0,0,0,0,0\n' | cmp - "$work/stats"

# Compare in-memory and spilled results, including ranked NULLs and ties.
for cap in 131072 8192; do
    "${demo[@]}" --stats --groups-in-memory "$cap" --scratch-mib 16 -q "$query" \
        >"$work/rows" 2>"$work/stats"
    printf 'NULL,2440\n1,1\n2,1\n3,1\n4,1\n' | cmp - "$work/rows"
    IFS=, read -r files runs passes peak read_bytes written groups keys <"$work/stats"
    (( files==2 && groups==97561 && keys<=cap ))
    if (( cap < groups )); then
        (( keys==cap && runs>1 && passes>0 && peak>0 && peak<=16*1024*1024 && written>=read_bytes && read_bytes>0 ))
    else
        (( keys==groups-1 && !runs && !passes && !peak && !read_bytes && !written ))
    fi
done

expect_rejection "${demo[@]}" --groups-in-memory 8192 --scratch-mib 0 -q "$query"
expect_rejection "${demo[@]}" --dimension examples/orders.parquet -q "$query"
expect_rejection "${demo[@]}" --reads 3 -q "$query"
expect_rejection ./zeroduck --data-mib 1 -q "$query"
expect_rejection ./zeroduck --r2-pin missing --result-mib 0 -q "$query"
expect_rejection ./zeroduck --r2-pin missing --index-gets invalid -q "$query"
expect_rejection ./zeroduck --r2-pin missing --worker-job unused -q "$query"
expect_rejection ./zeroduck --r2-pin missing --r2-checkpoints --readers 2 -q "$query"
expect_rejection ./zeroduck --r2-pin missing --checkpoint-dir unused --r2-checkpoints -q "$query"
expect_rejection ./zeroduck --r2-pin missing --readers 2 --plan-only -q "$query"
expect_rejection ./zeroduck --resume-job unused --readers 1
expect_rejection ./zeroduck --resume-job unused --checkpoint-dir unused
# Use only the examples directory as a read-only mount for stdin on desktop.
root=$PWD
work=$root/$work
cd examples
printf '3\norders-a.parquet\norders-b.parquet\nmissing.parquet\n' |
    expect_rejection ../zeroduck --files-from - --groups-in-memory 8192 -q "$query"
printf '2\norders.parquet\norders.parquet\n' |
    ../zeroduck --files-from - -q 'SELECT count(*) FROM t' >"$work/rows"
printf '10\n' | cmp - "$work/rows"
echo 'Streaming CLI passed scalar, in-memory, spilled, duplicate, quota and failure checks.'
