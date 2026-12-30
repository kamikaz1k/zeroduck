#!/bin/bash
# Run from the disposable Linux ARM64 test directory after prepare-guest.sh.
# No Python or other query code between exec and the result.
set -euo pipefail
export LC_ALL=C MALLOC_ARENA_MAX=2
ulimit -c 0
ulimit -v 3145728
cpu=${CPU:-0}
part=${1:-standard}
dest=report/$part
case $part in standard|many|paths|lists) ;; *) exit 2 ;; esac
if [[ -e $dest ]]; then
    echo "Preserve or move the old $dest before rerunning." >&2
    exit 2
fi
mkdir -p "$dest" temp
cc -O2 -Wall -Wextra -Werror "$(dirname "$0")/meter.c" -o measure
if [[ ! -x ./stream || ! -x ./duckdb ]]; then exit 2; fi
./duckdb -version > "$dest/duck.txt"
sha256sum stream duckdb > "$dest/programs.sha256"
count='SELECT count(*) FROM t;'
scalar='SELECT count(*),sum(l_extendedprice),min(l_extendedprice),max(l_extendedprice) FROM t;'
small='SELECT l_partkey,count(*) FROM t WHERE l_partkey<=1000 GROUP BY 1 ORDER BY 2 DESC,1 LIMIT 10;'
top='SELECT l_partkey,count(*) FROM t GROUP BY 1 ORDER BY 2 DESC,1 LIMIT 10;'
all='SELECT l_partkey,count(*) FROM t GROUP BY 1 ORDER BY 2 DESC,1;'
orders='SELECT l_orderkey,count(*) FROM t GROUP BY 1 ORDER BY 2 DESC,1 LIMIT 10;'
many_total='SELECT count(*),sum(v),min(v),max(v) FROM t;'
many_group='SELECT k,count(*) FROM t GROUP BY 1 ORDER BY 2 DESC,1;'

echo 'workload,mode,round,code,ns,user_us,system_us,peak_kib,files,runs,passes,peak_scratch,read_bytes,write_bytes,groups,peak_keys' >"$dest/runs.csv"
echo 'workload,mode,rows,sha256' >"$dest/answers.csv"

benchmark() {
    local task=$1 data=$2 stmt=$3 repeat=$4
    shift 4
    local -a modes=("$@")
    local n=${#modes[@]} path="$data.paths" source="'$data/*.parquet'" setup= mode r i code stats extra want="$dest/$task.expected" sql
    if [[ $data == many ]]; then
        path=many.sorted
        source="'many/*/*.parquet'"
        cp "${task%.list}" "$want"
    elif [[ $data == p* ]]; then
        path=$data
        echo "$((${data#p} * 64))" > "$want"
    else
        # Reference generation is outside timing. Use the raw query on
        # the very same files. Guest QA also checks independent oracles.
        sql=${stmt/ FROM t/ FROM read_parquet($source)}
        taskset -c "$cpu" ./duckdb -batch -csv -noheader -nullvalue NULL -init /dev/null :memory: \
            -c "SET threads=1; SET memory_limit='256MiB'; $sql" >"$want"
    fi
    if [[ $part == paths || $part == lists ]]; then
        # The fixtures here have simple unquoted paths. Both readers now
        # get identical list bytes, including for distinct physical files.
        source="getvariable('paths')"
        setup="SET VARIABLE paths = (SELECT list(p) FROM read_csv('$path',skip=1,auto_detect=false,header=false,columns={'p':'VARCHAR'}));"
    fi
    printf '%s\t%s\t%s\n' "$task" "$path" "$stmt" >> "$dest/queries.tsv"
    for ((r=0; r<=repeat; r++)); do
        for ((i=0; i<n; i++)); do
            mode=${modes[$(((r+i)%n))]}
            code=0
            stats=,,,,,,,
            if [[ $mode == z* ]]; then
                # Anonymous files are created only if the hash table fills up.
                timeout 180 taskset -c "$cpu" ./measure met ./stream --sql "$stmt" "${mode#z}" 256 temp 1 \
                    <"$path" >answer 2>diag || code=$?
                if (( code == 0 )); then
                    stats=$(cat diag)
                    [[ $stats =~ ^[0-9]+(,[0-9]+){7}$ ]] || { cat diag >&2; exit 1; }
                fi
            else
                sql=${stmt/ FROM t/ FROM read_parquet($source)}
                extra=
                if (( r==0 )) && [[ $part != paths ]]; then
                    extra="SET enable_profiling='json'; SET profiling_output='$dest/$task-$mode.json';"
                fi
                timeout 180 taskset -c "$cpu" ./measure met ./duckdb -batch -csv -noheader -nullvalue NULL \
                    -init /dev/null :memory: -c "SET threads=1; SET memory_limit='${mode#d}MiB'; SET temp_directory='temp'; SET max_temp_directory_size='256MiB'; $setup $extra $sql" >answer 2>diag || code=$?
            fi
            [[ $code == "$(cut -d, -f1 met)" ]] || { echo "missing timer for $task $mode ($code)" >&2; exit 1; }
            printf '%s,%s,%d,%s,%s\n' "$task" "$mode" "$r" "$(cat met)" "$stats" >>"$dest/runs.csv"
            if (( code )); then
                if [[ $mode == d512 && $data == p1000000 && $code == 1 && ! -s answer ]] && grep -Fq 'Out of Memory' diag; then
                    cp diag "$dest/$task-$mode.error"
                    echo "$task $mode reached the process limit" >&2
                    continue
                fi
                cat diag >&2
                echo "unexpected status $task $mode $code" >&2
                exit 1
            fi
            cmp "$want" answer
            if (( r==0 )); then
                printf '%s,%s,%s,%s\n' "$task" "$mode" "$(wc -l <answer)" "$(sha256sum answer |cut -d' ' -f1)" >>"$dest/answers.csv"
            fi
        done
    done
    echo "$task complete" >&2
}
: > "$dest/queries.tsv"
case $part in
standard)
    benchmark scalar sf1 "$scalar" 7 z131072 d64
    benchmark narrow window "$scalar" 7 z131072 d64
    benchmark small sf1 "$small" 7 z131072 d64
    benchmark parts sf1 "$top" 7 z131072 d64 z32768 d16 z4096
    benchmark ranked sf1 "$all" 5 z131072 d64 z4096
    benchmark orders sf1 "$orders" 5 z131072 d128
    benchmark shards window "$top" 5 z131072 d64
    benchmark wide wide "$all" 5 z131072 z4096 d64 ;;
many)
    benchmark many.scalar many "$many_total" 3 z8192 d512
    benchmark many.group many "$many_group" 3 z8192 d512 ;;
paths)
    benchmark p65536 p65536 "$count" 3 z131072 d512
    benchmark p1000000 p1000000 "$count" 3 z131072
    # One bounded attempt. Keep a rejection separate from timed completions.
    benchmark million-control p1000000 "$count" 0 d512 ;;
lists)
    benchmark parts.list sf1 "$top" 7 z131072 d64
    benchmark many.group.list many "$many_group" 3 z8192 d512 ;;
*) exit 2 ;;
esac
