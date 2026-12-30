#!/bin/bash
# Same signed-key page walk as the list reader. Require physical skipping
# as well as the right result, since a silent fallback can pass every sum.
set -euo pipefail
export LC_ALL=C
./tree-ids window/index.zdp <window/all.req | cmp - window/all.out
echo "200,000 complete global lists and one miss matched" >&2
parts=(window/*.parquet)
[[ ${#parts[@]} == 1024 ]]
stmt="SELECT count(*),sum(l_extendedprice) FROM t WHERE l_partkey=15;"
expected='41,1020236.15'
check() {
    local index=$1 pin=$2 status=$3 actual code=0
    actual=$(./tree-local --sql "$stmt" "l_partkey:$pin:window/$index" '' "${parts[@]}") || code=$?
    if [[ $status == scan ]]; then
        [[ $code == 2 && -z $actual ]] || { echo "Skipped file unexpectedly $index $pin" >&2; exit 1; }
    else
        [[ $code == 0 && $actual == "$expected" ]] || { echo "Wrong result $index $pin $code $actual" >&2; exit 1; }
    fi
}
# A correct scan must recheck actual values, including in overfull lists.
for file in index.zdp all.zdp narrow.zdp; do check "$file" win-v001 ok; done
check untrusted.old win-v002 ok
check index.zdp win-v002 ok
# The first file is needed to bind the schema. Poison a noncandidate after
# that file. A scan now has to fail. A verified selective path still works.
parts[1]=absent.parquet
check index.zdp win-v001 ok
check narrow.zdp win-v001 ok
check all.zdp win-v001 scan
check index.zdp win-v002 scan
check untrusted.old win-v002 scan
for f in window/*.bad; do check "${f#window/}" win-v001 scan; done
# An extra path beyond the bound must keep the unfiltered input.
parts+=(window/0000.parquet)
check index.zdp win-v001 scan
echo "1,024-file SQL selection, high IDs, damaged maps and count limits passed" >&2
