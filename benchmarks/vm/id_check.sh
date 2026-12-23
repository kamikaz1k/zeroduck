#!/bin/bash
# Compare complete outputs, including groups with identical counts.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /binset/"${READER:-id-count}" "$tmp/reader"
cp -r /binset/id-fixtures "$tmp/data"
sha256sum "$tmp/reader" ./duckdb
tests=0 failed=0
for f in "$tmp/data/"*.parquet; do
  if [[ $f == */bad-* ]]; then
    for mode in @ '#' distinct; do
      status=0
      pair=('*' "$mode")
      if [[ $mode == distinct ]]; then pair=('%' '@'); fi
      timeout 4 "$tmp/reader" id nn 0 "${pair[@]}" "$f" >"$tmp/out" || status=$?
      [[ $status == 2 && ! -s "$tmp/out" ]] || { echo "bad input accepted $f $mode $status"; exit 1; }
      ((failed+=1))
    done
    continue
  fi
  for op in nn nu eq lt range mixed; do
    case $op in
      nn) pred=(nn 0); where="id IS NOT NULL" ;;
      nu) pred=(nu 0); where="id IS NULL" ;;
      eq) pred=(eq 1); where="id=1" ;;
      lt) pred=(lt 8); where="id<8" ;;
      range) pred=(ge '-97&lt11'); where="id>=-97 AND id<11" ;;
      mixed) pred=(lt '-98|gt1'); where="id< -98 OR id>1" ;;
    esac
    for mode in @ '#' distinct; do
      pair=('*' "$mode")
      if [[ $mode == @ ]]; then
        sql="SELECT count(*) FROM '$f' WHERE $where"
      elif [[ $mode == distinct ]]; then
        pair=('%' '@')
        # Scalar DISTINCT accepts one predicate on this key.
        if [[ $op == range || $op == mixed ]]; then
          status=0
          timeout 4 "$tmp/reader" id "${pred[@]}" "${pair[@]}" "$f" >"$tmp/actual" || status=$?
          [[ $status == 2 && ! -s "$tmp/actual" ]] || { echo "unexpected compound DISTINCT $f $op"; exit 1; }
          continue
        fi
        sql="SELECT count(DISTINCT id) FROM '$f' WHERE $where"
      else
        sql="SELECT coalesce(id::VARCHAR,'NULL'),count(*) FROM '$f' WHERE $where GROUP BY id"
      fi
      ./duckdb -batch -bail -csv -noheader -c "$sql" | sort >"$tmp/oracle"
      timeout 4 "$tmp/reader" id "${pred[@]}" "${pair[@]}" "$f" | sort >"$tmp/actual" ||
        { echo "reader failed $f $op $mode"; exit 1; }
      cmp "$tmp/actual" "$tmp/oracle" || { echo "$f $op $mode"; diff -u "$tmp/oracle" "$tmp/actual" | head; exit 1; }
      ((tests+=1))
    done
  done
  for op in and or chain by; do
    case $op in
      and) args=(--and id gt -73 n lt 4 '*' '@'); where="n<4 AND id> -73" ;;
      or) args=(--or id lt 11 n ge 5 '*' '@'); where="n>=5 OR id<11" ;;
      chain) args=(--and id ge '-98&lt7' --or n eq 1 --and id nn 0 n lt 4 '*' '@')
        where="((n<4 AND id>=-98 AND id<7) OR n=1) AND id IS NOT NULL" ;;
      by) args=(--by n --or id gt 9 id le -72 '*' '#'); where="id<= -72 OR id>9" ;;
    esac
    sql="SELECT count(*) FROM '$f' WHERE $where"
    if [[ $op == by ]]; then sql="SELECT n,count(*) FROM '$f' WHERE $where GROUP BY n"; fi
    ./duckdb -batch -bail -csv -noheader -c "$sql" | sort >"$tmp/oracle"
    timeout 4 "$tmp/reader" "${args[@]}" "$f" | sort >"$tmp/actual" ||
      { echo "reader failed $f $op"; exit 1; }
    cmp "$tmp/actual" "$tmp/oracle" || { echo "$f $op"; diff -u "$tmp/oracle" "$tmp/actual" | head; exit 1; }
    ((tests+=1))
  done
done
echo "$tests full outputs matched and $failed malformed inputs rejected"
