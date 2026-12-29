#!/bin/bash
# Keep the pinned SQL front end intact through binding. The only changes
# are the two ELF segment lengths and the transfer at s1604. No assembler.
set -euo pipefail
cd "$(dirname "$0")"
export LC_ALL=C
bash ../sql/join/source.sh --buffered |
  awk -f ../sql/join/compact/copy.awk - ../sql/join/compact/{common,shared}.hex |
  awk '{
      for(i=1;i<=NF;i++){
        if(n==24||n==26){if($i!="dc210100")exit 2; $i="1c290100"}
        if(n==13808){if($i!="1f2003d5")exit 2; $i="87120014"}
        printf "%s%s",$i,(n%4==3?"\n":" ")
        n++
      }
  }END{print "";if(n!=18551)exit 2}'
for pair in native-bind:128 native-plan:224 native-ranges:88 native-empty:24;do
    file=${pair%:*}.hex
    awk -v expected="${pair#*:}" '!/^;/{n+=NF}END{if(n!=expected)exit 2}' "$file"
    cat "$file"
done
