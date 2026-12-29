#!/bin/bash
# Only select handwritten words. Reject drift in the production reader.
set -euo pipefail
cd "$(dirname "$0")"
export LC_ALL=C
mode=${1:-bound}
if [[ $mode == capped ]]; then
  bash source.sh grouped | awk '
  /^;/ { print; next }
  {for(i=1;i<=NF;i++){
    if(n==24||n==26){if($i!="bc260100")exit 2; $i="0c270100"}
    if(n==4792){if($i!="df2200f1")exit 2; $i="f7360014"}
    print $i; n++
  }} END{if(n!=18863)exit 2}'
  cat workers.hex
  exit
fi
if [[ $mode == fold ]]; then
  sed 's/3404000000000000/8404000000000000/g;s/ef0300aa 01000014/ef0300aa a6000014/' build.hex
  cat binary.hex
  exit
fi
[[ $mode == bound || $mode == groups || $mode == segments || $mode == grouped ]] || exit 2
bash ../sql/join/source.sh --buffered |
  awk -f ../sql/join/compact/copy.awk - ../sql/join/compact/{common,shared}.hex |
  awk -v mode="$mode" '{
      for(i=1;i<=NF;i++){
        if(n==24||n==26){
          if ($i!="dc210100")exit 2
          $i=mode=="bound"?"1c250100":(mode=="groups"?"dc220100":(mode=="grouped"?"bc260100":"4c230100"))
        }
        if(n==13808 && mode=="grouped"){ if ($i!="1f2003d5")exit 2; $i="c7120094" }
        if(mode=="bound"){
          if(n==13808){ if ($i!="1f2003d5")exit 2; $i="87120094" }
        } else {
          if(n==13816){ if ($i!="421001cb")exit 2; $i="7f120014" }
          if(n==13841){ if ($i!="208500f8")exit 2; $i="72120014" }
          if(n==342){ if ($i!="b1270014")exit 2; $i="41470014" }
          if(n==2686){ if ($i!="fa080014")exit 2; $i="2d3e0014" }
          if(n==2209 && mode=="segments"){ if ($i!="740300b4")exit 2; $i="16400014" }
        }
        printf "%s%s",$i,(n%4==3?"\n":" ")
        n++
      }
  }END{print "";if(n!=18551)exit 2}'
if [[ $mode == groups ]]; then cat groups.hex; exit; fi
if [[ $mode == segments ]]; then cat groups.hex segments.hex; exit; fi
if [[ $mode == grouped ]]; then
  # Read a generated selector in the SQL arena rather than argv3. ZDG1
  # validates the group count separately from the number of input files.
  sed 's/ec1340f9 6d0640f9/6cc64791 6d0640f9/' groups.hex
  sed -e 's/2a29a672/ea28a672/' -e 's/690640f9 bf02096b c1080054/a9060051 3ffd0371 c8080054/' \
    -e 's/5f0114eb 61070054/4c000014 1f2003d5/' route.hex
else cat route.hex; fi
# The CLI search body uses the identical frame and local displacements.
# Its branch to a CLI-specific error exit is unnecessary after route's limit.
sed -n '/^; 66 begin shared search/,/^; 104 return/{ /^; 104 return/!p; }' probe.hex | sed 's/7f430071 a8f7ff54/7f430071 1f2003d5/'
if [[ $mode == grouped ]];then
  cat route-groups.hex
  sed -n '/^; 192 unmap/,$p' finish.hex
  cat span.hex
else cat finish.hex; fi
