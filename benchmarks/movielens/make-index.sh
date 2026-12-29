#!/bin/bash
# One grouping per input file or group. Keep immutable partials for refresh.
set -euo pipefail
export LC_ALL=C
cd /tmp/ml32
layout=$1 format=${3:-text}
[[ $layout =~ ^(u1|u32|m32|u128|g256)$ ]]
group=0 source=$layout advance=1
if [[ $layout == g256 ]];then group=1 source=u32 advance=8;fi
if [[ $format == binary || $format == one ]];then
  reader=./extract merger=./fold segment=$format/$layout catalog=$format/$layout.zdi
  if [[ $format == one ]];then reader=./one;segment=serial/$layout;catalog=serial/$layout.zdi;fi
else
  reader=./zero merger=./build segment=segments/$layout catalog=$layout.zdi
  if (( group ));then reader=./groups;fi
fi
mkdir -p "$segment"
if [[ ${2:-} != fold ]]; then
  next=0
  for part in "$source"/*.parquet; do
    for ((i=0;i<advance;i++)); do
      printf -v dest '%s/%03d.keys' "$segment" "$next"
      selector=
      if (( group ));then printf -v selector '%08d,' $((10**i));fi
      "$reader" --sql 'SELECT movie_id,count(*) FROM t GROUP BY movie_id;' "$selector" '' "$part" >"$dest.pending"
      mv "$dest.pending" "$dest"
      ((++next))
    done
  done
  [[ $next == "${layout:1}" ]]
fi
"$merger" "$segment"/*.keys >"$catalog.pending"
mv "$catalog.pending" "$catalog"
