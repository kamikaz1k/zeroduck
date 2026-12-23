#!/bin/bash
# Full groups under both schedulers, including inactive and shared workers.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /binset/"${READER:-page-half}" "$tmp/reader"
cp -r /binset/page-fixtures "$tmp/data"
sha256sum "$tmp/reader" ./duckdb
for shape in plain checked v2 mixed mixed-live mixed-return dict tail; do
  files=("$tmp/data/$shape.parquet")
  for ((i=1;i<8;i++)); do files+=("$tmp/data/emptygate.parquet"); done
  printf -v paths "'%s'," "${files[@]}"
  for test in fused independent or chain; do
    case "$test" in
      fused) args=(--by k --and k ne :); where="gate=1 AND k<>''" ;;
      independent) args=(--by k); where="gate=1" ;;
      or) args=(--by k --or k ne :); where="gate=1 OR k<>''" ;;
      chain) args=(--by k --and n lt 3 --and k ne :); where="gate=1 AND n<3 AND k<>''" ;;
    esac
    sql="SELECT coalesce('0x'||hex(k),'NULL'),count(*) FROM read_parquet([${paths%,}],union_by_name=true) WHERE $where GROUP BY k;"
    ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" | sort >"$tmp/oracle"
    for schedule in '+#' '^#' '#'; do
      timeout 12 "$tmp/reader" "${args[@]}" gate eq 1 '*' "$schedule" "${files[@]}" | sort >"$tmp/result"
      cmp "$tmp/result" "$tmp/oracle" || { echo "$shape $test $schedule mismatch"; diff -u "$tmp/oracle" "$tmp/result" | head -10; exit 1; }
    done
    echo "$shape $test $(wc -l <"$tmp/result") $(sha256sum <"$tmp/result")"
  done
done
for mode in '+#' '^#'; do
  for shape in reject damaged; do
    files[0]="$tmp/data/$shape.parquet"
    for ((i=0;i<10;i++)); do
      s=0
      timeout 12 "$tmp/reader" --by k --and k ne : gate eq 1 '*' "$mode" "${files[@]}" >"$tmp/result" || s=$?
      [[ $s == 2 && ! -s $tmp/result ]] || { echo "failure $mode $shape exit $s"; exit 1; }
    done
    echo "$shape $mode 10 clean rejections"
  done
done
