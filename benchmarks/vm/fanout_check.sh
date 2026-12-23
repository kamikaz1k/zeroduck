#!/bin/bash
# Compare complete groups, tied counts, rankings and rejection of late damage.
set -euo pipefail
export LC_ALL=C HOME=/tmp
source /scripts/vm/scan_cases.sh
(($#))
tmp=$(mktemp -d ./fanout-check.XXXXXXXX)
trap 'rm -rf "$tmp"' EXIT
for reader in "$@"; do cp "/binset/$reader" "$tmp/"; done
sha256sum "$tmp"/* ./duckdb
fixtures=/tmp/holdout/fanout
for layout in ${LAYOUTS:-one wide hot sparse}; do
  scan_setup "composite-$layout"
  for shape in ${SHAPES:-composite leaders distinct users spike}; do
    [[ $shape != spike || $layout == hot ]] || continue
    cmd=(--by s s ne : n)
    damage=n
    case $shape in
      composite) agg='#c10' ;;
      leaders)
        cmd=(--by s s starts_with :lead n)
        agg='#c64'
        sql="SELECT coalesce(n::VARCHAR,'NULL'),'0x'||hex(s),count(*) FROM read_parquet([${paths%,}]) WHERE starts_with(s::VARCHAR,'lead') GROUP BY 1,2" ;;
      distinct|users|spike)
        measure=n
        if [[ $shape == users ]]; then measure=u; fi
        if [[ $shape == spike ]]; then
          # More than 524288 non-adjacent observations of one pair.
          files=("${files[@]}" "${files[@]}" "${files[@]}" "${files[@]}")
          printf -v paths "'%s'," "${files[@]}"
        fi
        damage=$measure
        agg='#d'
        cmd=(--by s s ne : "$measure")
        sql="SELECT '0x'||hex(s),count(DISTINCT $measure) FROM read_parquet([${paths%,}]) WHERE s<>''::BLOB GROUP BY 1" ;;
      *) exit 2 ;;
    esac
    ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/ref"
    [[ -s $tmp/ref ]]
    if [[ $shape == composite ]]; then
      canonicalize_rank "$tmp/ref"
    else
      sort -o "$tmp/ref" "$tmp/ref"
    fi
    for schedule in + ^; do
      for reader in "$@"; do
        for ((i=1;i<=${REPEATS:-1};i++)); do
          mode=$schedule$agg
          timeout 60 "$tmp/$reader" "${cmd[@]}" "$mode" "${files[@]}" >"$tmp/out" ||
            { echo "query failure $reader $layout $shape $mode"; exit 1; }
          if [[ $shape == composite ]]; then
            canonicalize_rank "$tmp/out"
          else
            sort -o "$tmp/out" "$tmp/out"
          fi
          cmp "$tmp/ref" "$tmp/out" || { echo "mismatch $reader $layout $shape $mode"; exit 1; }
          status=0
          timeout 60 "$tmp/$reader" "${cmd[@]}" "$mode" "${files[@]}" "$fixtures/bad-$damage.parquet" >"$tmp/bad" || status=$?
          [[ $status == 2 && ! -s $tmp/bad ]] || { echo "damage $reader $layout $shape $mode $status"; exit 1; }
        done
      done
      echo "$layout $shape $schedule$agg $(wc -l <"$tmp/ref") groups · $(($# * ${REPEATS:-1})) matches and late rejections $(sha256sum <"$tmp/ref")"
    done
  done
done
