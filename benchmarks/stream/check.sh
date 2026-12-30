#!/bin/bash
# This is a native black-box regression test, run from a private working directory.
set -euo pipefail
export LC_ALL=C
ulimit -c 0
mkdir -p temp report
reader=./stream
count='SELECT count(*) FROM t;'
group='SELECT l_partkey,count(*) FROM t GROUP BY 1 ORDER BY 2 DESC,1;'
top='SELECT l_partkey,count(*) FROM t GROUP BY 1 ORDER BY 2 DESC,1 LIMIT 10;'
scalar='SELECT count(*),count(l_partkey),sum(l_partkey),min(l_partkey),max(l_partkey) FROM t;'
actual=answer.csv
compared=0
rejections=0

require_empty() {
    if [[ -s $actual ]] || [[ -n $(ls -A temp) ]]; then
        echo "Unexpected output or surviving scratch file" >&2
        exit 1
    fi
}
reject() {
    local code=0
    "$@" >"$actual" 2>rejected.err || code=$?
    if (( code!=2 )); then
        echo "Expected rejection, got $code from $*" >&2
        exit 1
    fi
    require_empty
    rejections=$((rejections+1))
}
check_text() {
    local expected=$1
    shift
    "$@" >"$actual"
    printf '%s\n' "$expected" | cmp - "$actual"
    compared=$((compared+1))
}
duck() {
    ./duckdb -batch -csv -noheader -nullvalue NULL -init /dev/null :memory: -c "SET threads=1; $1"
}

# Verify the public wrapper and the unchanged control image.
check_text '100000,94117,-4678,-100,100' ./app/zeroduck --files-from qa/orders.paths \
    -q 'SELECT count(*),count(amount),sum(amount),min(amount),max(amount) FROM t;'
check_text $'NULL,2440\n1,1\n2,1\n3,1\n4,1' ./app/zeroduck --files-from qa/orders.paths \
    -q 'SELECT customer_id,count(*) FROM t GROUP BY 1 ORDER BY 2 DESC,1 LIMIT 5;' \
    --scratch-dir temp --scratch-mib 16 --groups-in-memory 8192
check_text 6001215 ./app/zeroduck --files-from - -q "$count" <sf1.paths
check_text 6001215 ./baseline --sql "$count" '' '' sf1/*.parquet
reject ./app/zeroduck --files-from qa/orders.paths --dimension p -q "$count"
reject ./app/zeroduck --files-from qa/orders.paths -q "$count" p
reject ./app/zeroduck --scratch-mib 1 -q "$count"
reject ./baseline --sql "$top" '' '' sf1/*.parquet
reject ./baseline --sql "$top" '' '' window/*.parquet

# The fixtures include V1/V2, dictionary/plain, three codecs, reordered
# fields, empty files, signed endpoints, duplicates, skew and ties.
qa_count=0
while IFS=$'\t' read -r id name cap kind statement; do
    "$reader" --sql "$statement" "$cap" 32 temp 1 <"qa/$name.paths" >"$actual" 2>stats
    cmp "$actual" "qa/$id.want"
    IFS=, read -r files runs passes peak bytes written groups keys <stats
    [[ $files == "$(head -1 "qa/$name.paths")" ]]
    (( keys<=cap && peak<=32*1024*1024 && bytes<=written ))
    if [[ $kind == scalar ]]; then (( groups==0 && keys==0 )); fi
    if (( !runs )); then (( !passes && !peak && !bytes && !written )); fi
    qa_count=$((qa_count+1))
done <qa/cases.tsv
test "$qa_count" = 361
echo "$qa_count DuckDB-generated cases matched"

for n in 65535 65536 1000000; do
    check_text "$((n*64))" "$reader" --sql "$count" 1 0 temp <"p$n"
done
# Check 65,537 *different* files. The directory listing is intentionally
# out of order in the manifest. Both limits must be crossed at once.
test "$(find many -type f | wc -l)" = 65537
for trial in scalar group; do
    if [[ $trial == scalar ]]; then
        query='SELECT count(*),sum(v),min(v),max(v) FROM t;'
    else
        query='SELECT k,count(*) FROM t GROUP BY 1 ORDER BY 2 DESC,1;'
    fi
    (ulimit -n 16; "$reader" --sql "$query" 8192 256 temp 1 <many.paths >"$actual" 2>stats)
    cmp "$actual" "many.$trial"
    if [[ $trial == group ]]; then
        grep -Eq '^65537,25,4,[0-9]+,[0-9]+,[0-9]+,196612,8192$' stats
    fi
    compared=$((compared+1))
done
echo "File counts and distinct objects matched"

# Check every grouped result on the regular, narrow and NULL-heavy samples.
for data in sf1 window wide; do
    duck "CREATE VIEW t AS FROM '$data/*.parquet'; $group" >expected.csv
    for cap in 131072 32768 4096; do
        "$reader" --sql "$group" "$cap" 256 temp 1 <"$data.paths" >"$actual" 2>stats
        cmp "$actual" expected.csv
        compared=$((compared+1))
    done
done
# Repeat both sides of the old cliff inside a single file. The NULL key
# is separate even with exactly 131,072 non-null keys.
printf '2\nbounds/overflow.parquet\np\n' >cliff
for limit in 131071 131072 131073; do
    query="SELECT l_partkey,count(*) FROM t WHERE l_partkey<$limit OR l_partkey IS NULL GROUP BY 1 ORDER BY 2 DESC,1;"
    duck "CREATE VIEW t AS FROM read_parquet(['bounds/overflow.parquet','p']); $query" >expected.csv
    "$reader" --sql "$query" 131072 64 temp 1 <cliff >"$actual" 2>stats
    cmp "$actual" expected.csv
    IFS=, read -r files runs passes peak bytes written groups keys <stats
    (( groups==limit+1 ))
    if (( limit<=131072 )); then (( runs==0 && !written )); else (( runs==2 && written>0 )); fi
    compared=$((compared+1))
done
# Check beyond the top ten, including runs of ties crossing rank blocks.
# Reversing the file order changes the spill boundaries without changing
# the table. Hold the descriptor limit low all the way through the merge.
orders='SELECT l_orderkey,count(*) FROM t GROUP BY 1 ORDER BY 2 DESC,1;'
duck "CREATE VIEW t AS FROM 'sf1/*.parquet'; $orders" >expected.csv
test "$(wc -l <expected.csv)" = 1500000
{ head -1 sf1.paths; tac sf1.list; } >reversed.paths
for cap in 4096 131072; do
    if (( cap == 4096 )); then order=reversed; else order=sf1; fi
    (ulimit -n 16; "$reader" --sql "$orders" "$cap" 256 temp 1 <"$order.paths" >"$actual" 2>stats)
    cmp "$actual" expected.csv
    IFS=, read -r files runs passes peak bytes written groups keys <stats
    (( files==49 && groups==1500000 && keys==cap && runs>=12 && passes>=4 && peak<=256*1024*1024 ))
    compared=$((compared+1))
done
orders_sha=$(sha256sum expected.csv | cut -d' ' -f1)
echo "All counts, ranks and both sides of the grouping boundary matched"

# All-null, zero-byte chunks, a late empty file, terminal records split at
# a refill, and a legal path of exactly 4,095 bytes.
printf '3\np\nbounds/empty.parquet\np\n' >list
check_text '128,0,NULL,NULL,NULL' "$reader" --sql "$scalar" 1 0 nowhere <list
check_text 'NULL,128' "$reader" --sql "$group" 1 0 nowhere <list
printf '1\nbounds/empty.parquet\n' >list
check_text '0,0,NULL,NULL,NULL' "$reader" --sql "$scalar" 1 0 nowhere <list
"$reader" --sql "$group" 1 0 nowhere <list >"$actual"
require_empty
awk 'BEGIN{print 1;for(i=0;i<2047;i++) printf "./";print "p"}' >list
check_text 64 "$reader" --sql "$count" 1 0 temp <list
awk 'BEGIN{print 1;for(i=0;i<2048;i++) printf "./";print "p"}' >list
reject "$reader" --sql "$count" 1 0 temp <list
# 6 + 32765 * 2 = 65536. The sentinel EOF read must still reject extras.
awk 'BEGIN{print 32765;for(i=0;i<32765;i++)print "p"}' >list
test "$(wc -c <list)" = 65536
check_text 2096960 "$reader" --sql "$count" 1 0 temp <list
printf 'p\n' >>list
reject "$reader" --sql "$count" 1 0 temp <list

for bad in '' '0\n' '1\n' '-1\np\n' '1\n\n' '1\np' '2\np\n' '1\np\np\n' \
    '1\np\r\n' '1\np\0ignored\n' '9223372036854775808\np\n' '1x\np\n' '1\nmissing\n' \
    '2\np\nmissing\n' '2\np\nsf1/00.parquet\n' '1\nqa/cases.tsv\n'; do
    printf '%b' "$bad" >list
    reject "$reader" --sql "$count" 131072 256 temp <list
done
for bad in 0 -1 131073 9223372036854775808 j 1x; do
    reject "$reader" --sql "$count" "$bad" 256 temp <sf1.paths
done
for bad in -1 8796093022208 x; do
    reject "$reader" --sql "$count" 1 "$bad" temp <sf1.paths
done
for bad in 'SELECT count(DISTINCT k) FROM t' 'SELECT k,count(DISTINCT v) FROM t GROUP BY 1' \
    'SELECT tag,count(*) FROM t GROUP BY 1' 'SELECT k,tag,count(*) FROM t GROUP BY 1,2' \
    "SELECT count(*) FROM read_parquet('qa/part 1.parquet')" \
    'SELECT avg(k) FROM t' 'SELECT count(*) FROM t; SELECT count(*) FROM t'; do
    reject "$reader" --sql "$bad" 1 32 temp <qa/set02.paths
done
printf '2\nbounds/overflow.parquet\nmissing\n' >list
reject "$reader" --sql "$top" 8192 64 temp <list
printf '2\nbounds/overflow.parquet\nbounds/overflow.parquet' >list
reject "$reader" --sql "$top" 8192 64 temp <list
printf '2\nbounds/overflow.parquet\nsf1/00.parquet\n' >list
reject "$reader" --sql "$top" 8192 64 temp <list
reject "$reader" --sql "$top" 131072 256 absent <cliff
reject "$reader" --sql "$top" 131072 0 temp <cliff
reject "$reader" --sql "$top" 131072 1 temp <cliff
# The first temporary fits at 68 MiB. It is the combined high-water mark
# of two files that must be checked on the next generation.
reject "$reader" --sql "$top" 131072 68 temp <sf1.paths
"$reader" --sql "$top" 131072 69 temp <sf1.paths >"$actual"
duck "CREATE VIEW t AS FROM 'sf1/*.parquet'; $top" | cmp - "$actual"
compared=$((compared+1))
# Constrain the kernel, independently of the logical budget. Ignore the
# SIGXFSZ signal here to exercise the short write and EFBIG error path.
(
    trap '' XFSZ
    ulimit -f 64
    reject "$reader" --sql "$top" 8192 256 temp <cliff
)
rejections=$((rejections+1))
echo "$rejections clean rejections and $compared additional full checks"

# A writer pauses after the first file. Observe real kernel-backed scratch
# through the child's descriptors. Signal the reader without a cleanup hook.
mkfifo pending.pipe
trap 'rm -f pending.pipe' EXIT
for signal in TERM KILL; do
    exec 8<>pending.pipe
    ./app/zeroduck --files-from - -q "$top" --groups-in-memory 8192 --scratch-mib 64 \
        --scratch-dir temp <pending.pipe 8>&- >"$actual" &
    pid=$!
    printf '2\nbounds/overflow.parquet\n' >&8
    ready=0
    for ((attempt=0;attempt<500;attempt++)); do
        for descriptor in /proc/"$pid"/fd/*; do
            if [[ -s $descriptor && $(readlink "$descriptor") == "$PWD/temp/"*' (deleted)' ]]; then
                ready=1
                break 2
            fi
        done
        sleep 0.01
    done
    if (( !ready )); then
        kill -TERM "$pid" || true
        echo 'Scratch never became live' >&2
        exit 1
    fi
    require_empty
    kill -"$signal" "$pid"
    status=0
    wait "$pid" 2>/dev/null || status=$?
    exec 8>&-
    if [[ $signal == TERM ]]; then test "$status" = 143; else test "$status" = 137; fi
    test ! -d "/proc/$pid"
    require_empty
done
printf '2\nbounds/overflow.parquet\nbounds/overflow.parquet\n' >list
"$reader" --sql "$top" 8192 64 temp <list >"$actual"
duck "CREATE VIEW t AS FROM read_parquet(['bounds/overflow.parquet','bounds/overflow.parquet']); $top" | cmp - "$actual"
echo "TERM and KILL released scratch. Retry matched on both occurrences."
printf '{"duckdb_generated":%d,"extra_answers":%d,"clean_rejections":%d,"cancellations":2,"retry":1,"orders_sha256":"%s"}\n' \
    "$qa_count" "$compared" "$rejections" "$orders_sha" >report/native.json
