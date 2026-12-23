#!/bin/bash
# Accept any tied keys at the cutoff, but verify every count and the rank vector.
set -euo pipefail
export LC_ALL=C
cd /bench/query-tests/rank-ties
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
verify() {
  awk -v k="$1" -f /scripts/vm/verify_ties.awk "$2" "$3"
}
# Two valid winners tie. Duplicating a result, omitting a required winner,
# changing an integer in the last bit or moving a row must fail.
printf '%s\n' '9223372036854775806,0xEE,4' '0,0x01,3' '0,0x02,3' >"$tmp/check"
sed -n '1p;3p' "$tmp/check" >"$tmp/out"
verify 2 "$tmp/check" "$tmp/out"
# A reference cut in the middle of a tie is insufficient.
if awk -v k=2 -v cap=3 -f /scripts/vm/verify_ties.awk "$tmp/check" "$tmp/out"; then exit 1; fi
for edit in '1p;1p' '2p;3p' '1s/06,/07,/;1p;2p' '1p' '1h;2p;2g;2p'; do
  sed -n "$edit" "$tmp/check" >"$tmp/out"
  if verify 2 "$tmp/check" "$tmp/out"; then exit 1; fi
done
if ((!$#)); then set -- table; fi
for exe in "$@"; do
  if [[ $exe == table ]]; then reader=/bench/table; else reader=/bench/runtime-bin/$exe; fi
  sha256sum "$reader"
  tested=0
  for layout in small ties; do
    files=("$layout"-{0,1,2,0}.parquet)
    for shape in count nullable distinct partition composite; do
      cmd=(--by s s ne :); measure='*'; mode='#'; answer=$shape
      limits=(1 2 7 10 32 63 64 65 100)
      case $shape in
        nullable) cmd=(--by s p gt 0) ;;
        distinct) measure=n; mode='#d' ;;
        partition) measure=n; mode='#d4:'; answer=distinct; limits=(1 10 64) ;;
        composite) measure=n; mode='#c'; limits=(1 2 7 10 32 63 64) ;;
      esac
      for schedule in '' + '^'; do
        for k in "${limits[@]}"; do
          option="$schedule$mode$k"
          timeout 15 "$reader" "${cmd[@]}" "$measure" "$option" "${files[@]}" >"$tmp/out" &&
            verify "$k" "$layout-$answer.csv" "$tmp/out" || {
              echo "failed $exe $layout $shape $option"
              head -4 "$tmp/out"
              exit 1
            }
          ((++tested))
        done
      done
    done
  done
  echo "$exe matched $tested ranked outputs, including ties and zero distinct counts"
done
