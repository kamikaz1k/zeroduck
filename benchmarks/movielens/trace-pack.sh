#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
for reader in bound grouped capped paged; do
  out=.build/ml32/trace-$reader.hex
  awk -v r="$reader" '
    /^;/ {print; next}
    {for(i=1;i<=NF;i++){
       if(n==24||n==26)$i=r=="bound"?"7c250100":(r=="grouped"?"1c270100":(r=="capped"?"6c270100":"ec280100"))
       if(n==1629){if($i!="21000014")exit 2; $i=r=="bound"?"ea420014":(r=="grouped"?"52430014":(r=="capped"?"66430014":"ba430014"))}
       if(n==4985){if($i!="f9060014")exit 2; $i=r=="bound"?"d2350014":(r=="grouped"?"3a360014":(r=="capped"?"4e360014":"a2360014"))}
       if(n==18928&&r=="paged"){if($i!="abd8ff17")exit 2; $i="3f000014"}
       print $i;n++
    }}' ".build/ml32/$reader.hex" >"$out"
  if [[ $reader == bound ]]; then
    sed "s/bebcff17/26bdff17/;s/aed0ff17/16d1ff17/" engine/index/trace.hex >>"$out"
  elif [[ $reader == capped ]]; then
    sed "s/bebcff17/aabcff17/;s/aed0ff17/9ad0ff17/" engine/index/trace.hex >>"$out"
  elif [[ $reader == paged ]]; then
    sed "s/bebcff17/56bcff17/;s/aed0ff17/46d0ff17/" engine/index/trace.hex >>"$out"
    cat engine/index/trace-page.hex >>"$out"
  else cat engine/index/trace.hex >>"$out";fi
  .tools/zero pack --file "$out" --out ".build/vm-input/ml32/trace-$reader" --executable
done
