#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export LC_ALL=C
case "$1" in
  keys64)
    # Preserve the signed radix pass. The last 28 words emit raw keys.
    bash page-source.sh keys | sed '/^; Index build only/,$d'
    awk '!/^;/{n+=NF}END{if(n!=28)exit 2}' segments64.hex
    cat segments64.hex ;;
  keys)
    # Keep the reader's signed key radix pass. Bypass the frequency
    # selector and the second sort, since the resident probe uses bsearch.
    bash page-source.sh one | awk '
      /^;/ {print;next}
      {for(i=1;i<=NF;i++){
        if(n==44+5309){if($i!="93000014")exit 2;$i="86210014"}
        if(n==44+2159){if($i!="d92d0014")exit 2;$i="550c0014"}
        print $i;n++
      }}END{if(n!=18643)exit 2}' ;;
  one|cut-one)
    # These two writers always take one file. Dispatch a single owner
    # instead of eight helpers. For cut-one, include a size field even
    # when all rows were skipped, so all eight frames can be streamed.
    if [[ $1 == one ]];then base=source.sh mode=segments
    else base=page-source.sh mode=cut;fi
    bash "$base" "$mode" | awk -v m="$mode" '
      /^;/ {print;next}
      {for(i=1;i<=NF;i++){
        if(n==4792){if($i!="df2200f1")exit 2; $i="df0600f1"}
        if(m=="cut" && n==18615){if($i!="540300b4")exit 2; $i="1f2003d5"}
        if(m=="cut" && n==18618){if($i!="1f2003d5")exit 2; $i="740100b4"}
        print $i;n++
      }}END{if(n!=(m=="cut"?18691:18643))exit 2}' ;;
  pbuild)
    sed '/^; 60 parse/,$d' build.hex |
      sed 's/3404000000000000/3004000000000000/g;s/29050091/29090091/;s/400900b4/e0faffb4/'
    cat page-frames.hex
    sed -n '/^; 116 unmap/,/^; 176 header/{ /^; 176 header/!p; }' build.hex
    cat page-postings.hex ;;
  cut)
    bash source.sh segments | sed 's/458b8852 6529a672/450001cb 1f2003d5/' | awk '
      /^;/ {print;next}
      {for(i=1;i<=NF;i++){
        if(n==24||n==26){if($i!="4c230100")exit 2; $i="0c240100"}
        if(n==10723){if($i!="99f8ff17")exit 2; $i="f01e0014"}
        print $i;n++
      }}END{if(n!=18643)exit 2}'
    cat page-cut.hex ;;
  paged)
    bash source.sh capped | awk '
      /^;/ {print;next}
      {for(i=1;i<=NF;i++){
        if(n==24||n==26){if($i!="0c270100")exit 2; $i="5c280100"}
        if(n==10723){if($i!="99f8ff17")exit 2; $i="e01f0014"}
        j=n-18615
        if(j==116){if($i!="ea28a672")exit 2; $i="0a2aa672"}
        if(j==126){if($i!="29050011")exit 2; $i="29090011"}
        if(j==158){if($i!="8f0080d2")exit 2; $i="9e000014"}
        if(j==222){if($i!="adc10011")exit 2; $i="76000014"}
        if(j==209)print "1a00148b 5a0709cb 11000a8b 3f021aeb 68fdff54 b0ffff17"
        if(j<209||j>214) print $i
        n++
      }}END{if(n!=18883)exit 2}'
    awk '
      /^;/ {next}
      {for(i=1;i<=NF;i++){
        if(n==5)print "e40341f9 84804091 840040f9 e40400b4 84084091 84687d38 84040034"
        if(n==21)print "8424ce1a 24030037"
        if(n==45)$i="abd8ff17"
        if(n==47)$i="8ad8ff17"
        if(n<5||(n>11&&n<21)||n>22) print $i
        n++
      }}END{if(n!=48)exit 2}' page-cut.hex
    cat page-route.hex ;;
  *) exit 2 ;;
esac
