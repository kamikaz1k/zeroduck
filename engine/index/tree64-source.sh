#!/bin/bash
# Select the normal bound reader and its first 56 routing instructions.
# The same pread64 loop is shared by the raw verifier and SQL.
set -euo pipefail
cd "$(dirname "$0")"
export LC_ALL=C
awk '!/^;/{n+=NF}END{if(n!=124)exit 2}' tree64.hex
case "${1-}" in
  local)
    # Keep the signed binder and page walk byte-for-byte except for the
    # 1024-path bound, ZDP1 type and the list consumer after a hit.
    bash tree64-source.sh sql | awk '
      FNR==NR {if(!/^;/)for(i=1;i<=NF;i++) extra[m++]=$i;next}
      /^;/ {next}
      {for(i=1;i<=NF;i++){
        j=n-18551
        if(n==24||n==26){if($i!="3c260100")exit 2; $i="1c270100"}
        if(j==6){if($i!="3ffd00f1")exit 2; $i="3ffd0ff1"}
        if(j==83){if($i!="3f0101f1")exit 2; $i="3f0110f1"}
        if(j==94){if($i!="620640f9")exit 2; $i="020880d2"}
        if(j>=99&&j<128)$i=extra[j-99]
        if(j==156+30){if($i!="8f2aa672")exit 2; $i="0f2aa672"}
        printf "%s%s",$i,(n%4==3?"\n":" ")
        n++
      }} END{
        if(n!=18551+280||m!=85)exit 2
        print ""
        for(i=29;i<m;i++)print extra[i]
      }' tree64-local.hex -
    exit ;;
  ids)
    # The separate ZDP1 format stores a list offset, never a local bitmap.
    # Read the extra 64-bit group bound and branch to the ID-list routine.
    awk '!/^;/{n+=NF}END{if(n!=96)exit 2}' tree64-ids.hex
    sed -e 's/a003000000000000/2005000000000000/g' \
        -e 's/020280d2 1f2003d5/020380d2 1f2003d5/' \
        -e 's/e00313aa 020080d2/e00313aa 020880d2/' \
        -e 's/e00700a9 e20f01a9/98000014 1f2003d5/' \
        -e 's/5f4000f1/5f6000f1/' tree64-cli.hex
    sed 's/8f2aa672/0f2aa672/' tree64.hex
    cat tree64-ids.hex
    exit ;;
  probe)
    awk '!/^;/{n+=NF}END{if(n!=64+22)exit 2}' tree64-cli.hex
    cat tree64-cli.hex ;;
  sql)
    bash source.sh bound | awk '
      /^;/{next}
      {for(i=1;i<=NF;i++){
        if(n==24||n==26){if($i!="1c250100")exit 2; $i="3c260100"}
        if(n==18551+6){if($i!="3ffd03f1")exit 2; $i="3ffd00f1"}
        if(n==18551+11){if($i!="1f2003d5")exit 2; $i="1affffb4"}
        if(n==18551+27){if($i!="df010deb")exit 2; $i="0a000014"}
        if(n<18551+56)printf "%s%s",$i,(n%4==3?"\n":" ")
        n++
      }} END{print "";if(n!=18759)exit 2}'
    awk '!/^;/{n+=NF}END{if(n!=100)exit 2}' tree64-bind.hex
    cat tree64-bind.hex ;;
  *) exit 2 ;;
esac
cat tree64.hex
