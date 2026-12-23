#!/bin/bash
# Verify all counts, including ties, across repeated paths and worker economies.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp "/binset/${READER:?}" "$tmp/reader"
cp -r /binset/page-fixtures /binset/balance "$tmp/"
sha256sum "$tmp/reader" ./duckdb
verify_chain() {
  local name=$1 key=$2 filter=$3 damaged=$4 round status mode paths
  printf -v paths "'%s'," "${files[@]}"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8;
    SELECT coalesce('0x'||hex($key),'NULL'),count(*)
    FROM read_parquet([${paths%,}],union_by_name=true) WHERE $filter
    GROUP BY $key" | sort >"$tmp/oracle"
  test -s "$tmp/oracle"
  for mode in '+#' '^#'; do
    for ((round=1;round<=${REPEATS:-5};round++)); do
      timeout 30 "$tmp/reader" --by "$key" "${clauses[@]}" '*' "$mode" "${files[@]}" |
        sort >"$tmp/actual"
      cmp "$tmp/oracle" "$tmp/actual" || { echo "$name $mode $round"; exit 1; }
      status=0
      timeout 30 "$tmp/reader" --by "$key" "${clauses[@]}" '*' "$mode" "${files[@]}" "$damaged" >"$tmp/bad" || status=$?
      [[ $status == 2 && ! -s $tmp/bad ]] || { echo "$name $mode damage $status"; exit 1; }
    done
    echo "$name $mode ${REPEATS:-5} matches and late rejections $(wc -l <"$tmp/oracle") groups $(sha256sum <"$tmp/oracle")"
  done
}
p=$tmp/page-fixtures
# Launch helpers after owner retirements. A later ID page may resolve the
# dictionary stored before the first PLAIN page, including for null keys.
files=("$p/mixed-return.parquet" "$p/checked.parquet" "$p/plain.parquet" "$p/mixed-live.parquet")
for ((i=0;i<9;i++)); do files+=("$p/emptygate.parquet"); done
clauses=(--and n ge '1&lt4' --and gate eq 1 --and k ne : gate eq 1)
verify_chain pages k "gate=1 AND n>=1 AND n<4 AND k<>''" "$p/damaged.parquet"
clauses=(--or n eq 3 --and n ge 0 --and n lt 4 gate eq 1)
verify_chain disjunction k "(gate=1 OR n=3) AND n>=0 AND n<4" "$p/damaged.parquet"
clauses=(--and n ge 1 --and n ge '0&lt4' gate eq 1)
verify_chain final-range k "gate=1 AND n>=1 AND n<4" "$p/reject.parquet"
b=$tmp/balance
files=()
for i in 6 2 1 4 5 3 0 3 2 6 8; do files+=("$b/balance-$i.parquet"); done
clauses=(--and b ge '-26&lt42' --and s in ':,A,B,C,D,xxxEyy,xFy' --or g eq 0 a ge -3)
verify_chain membership s "(a>=-3 AND b>=-26 AND b<42 AND s IN ('','A','B','C','D','xxxEyy','xFy')) OR g=0" "$b/balance-damaged.parquet"
# The range must retain group 7057 as well as reject the 8xxx groups.
clauses=(--and b ge '-26&lt42' --and g le 7500 --and s ne : a ge -3)
verify_chain reordered s "a>=-3 AND b>=-26 AND b<42 AND g<=7500 AND s<>''" "$b/balance-damaged.parquet"
files=("$b/balance-1.parquet" "$b/balance-0.parquet" "$b/balance-2.parquet")
clauses=()
for ((i=0;i<257;i++)); do clauses+=(--and b ge '-37&lt39'); done
clauses+=(--and s ne : a ge -800)
verify_chain long s "a>=-800 AND b>=-37 AND b<39 AND s<>''" "$b/balance-damaged.parquet"
