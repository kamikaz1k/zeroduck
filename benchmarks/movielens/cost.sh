#!/bin/bash
# Compare text vs packed keys under the same clock. No query trials in parallel.
set -euo pipefail
cd /tmp/ml32
cp /inputs/ml32/segments extract
cp /inputs/ml32/{groups,fold,bound,one} .
sha256sum --quiet -c inputs.sha256
sha256sum extract fold groups build probe zero one >&2
echo 'name,wall_ns,user_us,system_us,peak_kib'
for layout in "$@"; do
  for ((i=1;i<=${PASSES:-5};i++));do
    options=(binary text one)
    for j in {0..2};do
      format=${options[(i-1+j)%3]}
      prefix=$layout-$format-$i
      for kind in build fold; do
        ./meter "$prefix-$kind" taskset -c 0-3 bash /scripts/movielens/make-index.sh "$layout" "$kind" "$format"
        p=$layout.zdi
        if [[ $format == binary ]]; then p=binary/$p;fi
        if [[ $format == one ]]; then p=serial/$p;fi
        [[ $(sha256sum "$p"|cut -d' ' -f1) == $(cut -d' ' -f1 /inputs/ml32/audit/"$layout"/index.sha256) ]]
      done
    done
    cmp "$layout.zdi" "binary/$layout.zdi"
    cmp "$layout.zdi" "serial/$layout.zdi"
  done
  wc -c "segments/$layout"/*.keys|tail -1|awk -v l="$layout" '{print l,"text",$1}' >&2
  wc -c "binary/$layout"/*.keys|tail -1|awk -v l="$layout" '{print l,"binary",$1}' >&2
  wc -c "serial/$layout"/*.keys|tail -1|awk -v l="$layout" '{print l,"one",$1}' >&2
done
