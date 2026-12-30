#!/bin/bash
# The fixture is private to this disposable working directory. No cloud clients.
set -euo pipefail
export LC_ALL=C
rejected() {
    local code=0
    "$@" >reply.bad || code=$?
    if [[ $code != 2 || -s reply.bad ]]; then
        echo "Expected status 2 with no answer from $1 for ${2:-frame}, got $code" >&2
        return 1
    fi
}
if [[ ${1:-} == depth ]];then
    exec ./tree-probe "$2.zdt" <"$2.req" >"$2.actual"
fi
if [[ ${1:-} == burst ]];then
    for ((i=0;i<24;i++));do cat sf1/inputs;done |
        ./ingest64 | cmp - <(for ((i=0;i<24;i++));do cat sf1/capture.want;done)
    exit
fi
if [[ ${1:-} == timing ]];then
    for rep in 1 2 3;do
        ./meter "burst-$rep" bash "$0" burst
    done
    for rep in 1 2 3 4 5;do
        for ((i=0;i<4;i++));do
            rank=$((1 + ((i+rep)%4)))
            name=depth/depth$rank
            ./meter "depth$rank-$rep" bash "$0" depth "$name"
            cmp "$name.actual" "$name.out"
        done
    done
    exit
fi
for name in sf1 wide;do
    ./tree-probe "$name/index.zdt" <"$name/full.req" | cmp - "$name/full.out"
    echo "$name every selected mask, page count and destination matched" >&2
done
./ingest64 <bounds/good.frames | cmp - bounds/good.want
for f in bounds/*.invalid; do rejected ./ingest64 <"$f"; done
for f in errors/*.bad; do rejected ./tree-probe "$f" <errors/high.req; done
for f in errors/{stale,zero,torn}.req;do rejected ./tree-probe errors/ok <"$f";done
# Leave a hole just above 4 GiB in a temporary guest-only file. The two
# physical pages must allocate less than 128 KiB combined on this filesystem.
cp errors/root high.zdt
dd if=errors/leaf of=high.zdt bs=64 seek=67109377 conv=notrunc status=none
[[ $(stat -c %s high.zdt) == 4295008384 ]]
[[ $(stat -c %b high.zdt) -lt 256 ]]
./tree-probe high.zdt <errors/high.req | cmp - errors/high.out
echo "sparse seek and malformed inputs passed" >&2
# The requested path is not materialized in the large synthetic pack.
rejected ./tree-probe depth/depth4.zdt <errors/unbuilt.req
# The list reader has its own format. Do not confuse global IDs with SQL slots.
for name in large depth; do
    ./tree-ids "post/$name.zdp" <"post/$name.req" | cmp - "post/$name.out"
done
for f in post/*.bad; do rejected ./tree-ids "$f" <post/large.req; done
echo "global group IDs and malformed list rejection passed" >&2
keysql='SELECT l_partkey,count(*) FROM t GROUP BY l_partkey;'
./backfill64 --sql "$keysql" '' '' bounds/nulls.parquet >empty.raw
[[ ! -s empty.raw ]]
# PyArrow's zero-row group is an unsupported input in the current reader.
# An error without output can never count as a verified empty index.
rejected ./backfill64 --sql "$keysql" '' '' bounds/empty.parquet
rejected ./backfill64 --sql "$keysql" '' '' bounds/overflow.parquet
rejected ./sql --sql 'SELECT count(*) FROM t WHERE l_partkey=15;' '' '' unsupported.parquet
# Poison one excluded path to confirm the native SQL route skips it.
# Missing pins, unsupported predicates and an old pin must retain all files.
parts=(wide/*.parquet)
parts[3]=absent.parquet
stmt='SELECT count(*),sum(l_extendedprice) FROM t WHERE l_partkey=9223372036854775807;'
out=$(./tree-sql --sql "$stmt" l_partkey:wide0001:wide/index.zdt '' "${parts[@]}")
[[ $out == '1,49620.16' ]]
for token in wide0002 short '' wide00011;do
    rejected ./tree-sql --sql "$stmt" "l_partkey:$token:wide/index.zdt" '' "${parts[@]}"
done
for predicate in 'l_partkey IN (15,4294967311)' 'l_partkey=15 OR l_partkey=4294967311' 'l_partkey<15';do
    rejected ./tree-sql --sql "SELECT count(*) FROM t WHERE $predicate;" l_partkey:wide0001:wide/index.zdt '' "${parts[@]}"
done
echo "key boundaries, negative files and optimized SQL file selection passed" >&2
# Each commit changes one relevant file in a fixed-width directory.
# Keep old views readable. Check stale, fresh, and unindexed answers.
query() {
    local binding=$1 pin=$2 ids=$3 key=$4 want=$5 image result id
    local -a paths=()
    for id in ${ids//,/ };do paths+=("wide/$id.parquet");done
    image=./tree-sql
    if [[ $binding == scan ]];then image=./sql; binding=
    else binding="l_partkey:$pin:changes/$binding.zdt";fi
    result=$("$image" --sql "SELECT count(*),sum(l_extendedprice) FROM t WHERE l_partkey=$key;" "$binding" '' "${paths[@]}")
    if [[ $result != "$want" ]];then
        echo "$pin $binding $key wanted $want got $result" >&2
        return 1
    fi
}
(cd changes && sha256sum -c --quiet pins)
n=0
while read -r old new key prior next before after;do
    query scan "$new" "$next" "$key" "$after"
    query "$old" "$old" "$prior" "$key" "$before" &
    previous=$!
    query "$old" "$new" "$next" "$key" "$after"
    wait "$previous"
    query "$new" "$new" "$next" "$key" "$after"
    n=$((n+4))
done <changes/versions.tsv
read -r old new key prior next before after <changes/versions.tsv
query "$old" "$old" "$prior" "$key" "$before"
[[ $n == 224 ]]
echo "$((n+1)) versioned SQL results matched" >&2
