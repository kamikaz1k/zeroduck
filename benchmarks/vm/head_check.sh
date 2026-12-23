#!/bin/bash
# A packed reader that exits at each new entry witnesses both decisions.
# The original rank-tie fixtures include repeated paths and nullable keys.
set -euo pipefail
export LC_ALL=C
cd /bench/query-tests/rank-ties
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
root=/bench/runtime-bin
sha256sum "$root"/{v47,rank-head,head-{parent,alloc}}
checks=0
for layout in small ties; do
  files=("$layout"-{0,1,2,0}.parquet)
  for sched in '' + '^'; do
    for kind in fused nullable two four eight adaptive long all distinct composite measure; do
      pred=(s ne :)
      mode='#'
      measure='*'
      answer=count
      limits=(1 10 64)
      reject=0
      case "$kind" in
        fused) reject=1 ;;
        nullable) pred=(p gt 0); reject=1; answer=nullable ;;
        two) measure='*2' ;;
        four) measure='*4' ;;
        eight) measure='*8' ;;
        adaptive) measure='*a' ;;
        long) limits=(65 96) ;;
        all) limits=('') ;;
        distinct) measure=n; mode='#d'; answer=distinct ;;
        composite) measure=n; mode='#c'; answer=composite ;;
        measure) measure=p; answer=measure; limits=(1 64) ;;
      esac
      for k in "${limits[@]}"; do
        for reader in v47 rank-head head-alloc head-parent; do
          args=(--by s "${pred[@]}" "$measure" "$sched$mode$k" "${files[@]}")
          echo "$layout $sched $kind $k $reader" >&2
          status=0
          timeout 20 "$root/$reader" "${args[@]}" >"$tmp/out" || status=$?
          if ((reject)) && [[ $reader == head-* ]]; then
            [[ $status == 2 && ! -s $tmp/out ]] || { echo "unexpected witness status $status"; exit 1; }
          elif [[ $answer == measure ]]; then
            # p is the named measure. A tie at K can change membership.
            # Check its key, count and sum against every original group.
            [[ $status == 0 ]]
            if [[ $reader == v47 ]]; then
              timeout 20 "$root/v47" --by s s ne : p '#' "${files[@]}" >"$tmp/all"
            fi
            awk -F, -v k="$k" 'NR==FNR{counts[FNR]=$2; full[$0]=1; n=FNR; next}
              !full[$0] || seen[$0]++ || counts[FNR]!=$2 {bad=1}
              {actual=FNR} END{exit (bad || !n || actual!=(n<k?n:k))}' "$tmp/all" "$tmp/out"
          else
            [[ $status == 0 ]]
            awk -v k="${k:-9999}" -f /scripts/vm/verify_ties.awk "$layout-$answer.csv" "$tmp/out"
          fi
          ((++checks))
        done
      done
    done
  done
done
echo "$checks ranking comparisons and exact path witnesses passed"
