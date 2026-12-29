#!/bin/bash
# Warm column method vs reopening Parquet. No catalog generation publication.
set -euo pipefail
export LC_ALL=C
cd /tmp/ml32
if [[ ${1-} == build ]];then
  if [[ $2 == decoded ]];then
    ./streaming capture "$3" "$4"
    ./fold "$4"/*.keys >"$4"/index
  else
    bash /scripts/movielens/make-index.sh "$3" build one
  fi
  exit
fi
sha256sum --quiet -c stream-pinned
sha256sum --quiet -c stream/column.sha256
sha256sum --quiet -c inputs.sha256
echo 'name,wall_ns,user_us,system_us,peak_kib'
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
for layout in u32 u128 g256;do
  dest=$work/$layout
  mkdir "$dest"
  expected=$(cut -d' ' -f1 /inputs/ml32/audit/"$layout"/index.sha256)
  for ((i=1;i<=${PASSES:-4};i++));do
    order=(decoded parquet)
    if ((i%2==0));then order=(parquet decoded);fi
    for format in "${order[@]}";do
      ./meter "$layout-$format-$i-build" taskset -c 0-3 bash /scripts/movielens/capture.sh build "$format" "$layout" "$dest"
      if [[ $format == decoded ]];then path=$dest/index;else path=serial/$layout.zdi;fi
      test "$(sha256sum "$path"|cut -d' ' -f1)" = "$expected"
    done
    cmp "$dest/index" "serial/$layout.zdi"
    echo "verified $layout $i $expected" >&2
  done
done
