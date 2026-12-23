#!/bin/bash
# Verify logical increments in both positions, including a reference to
# the preceding output. Detect omission of the last 16 bytes separately.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /inputs/window/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/window.sha256)
readers=(v47 block-{store,both,step})
for exe in "${readers[@]}" block-{first,second,lost}; do
  cp "/binset/$exe" "$tmp/"
  sha256sum "$tmp/$exe"
done
sha256sum ./duckdb "$tmp/expected"
matched=0
stops=0
caught=0
while read -r name width digest <&3; do
  [[ $name == pair-* ]] || continue
  file="$tmp/$name.parquet"
  ./duckdb -batch -bail -csv -noheader -c "SELECT '0x'||hex(k),count(*) FROM read_parquet('$file') GROUP BY k" >"$tmp/ref"
  [[ $(sha256sum <"$tmp/ref"|cut -c1-64) == "$digest" ]]
  for sched in '' + '^'; do
    for exe in "${readers[@]}" block-{first,second,lost}; do
      echo "$name $exe $sched" >&2
      status=0
      timeout 40 "$tmp/$exe" --by k k ne : '*' "$sched#" "$file" >"$tmp/out" || status=$?
      case $exe in
        block-first|block-second)
          [[ $status == 2 && ! -s $tmp/out ]]
          stops=$((stops+1))
          continue
          ;;
        block-lost)
          if ((width>48)); then
            [[ $status == 0 && -s $tmp/out ]]
            if cmp -s "$tmp/ref" "$tmp/out"; then echo "missed partial store $name" >&2; exit 1; fi
            caught=$((caught+1))
            continue
          fi
          ;;
      esac
      [[ $status == 0 ]]
      cmp "$tmp/ref" "$tmp/out"
      matched=$((matched+1))
    done
  done
  echo "$name matched $digest"
done 3<"$tmp/expected"
[[ $stops == 216 && $caught == 36 && $matched == 504 ]]
echo "$matched matches, $stops transfer checks and $caught incomplete writes detected"
