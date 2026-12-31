#!/bin/bash
# Keep the checked cursors from the SQL executable and omit its binder.
set -euo pipefail
cd "$(dirname "$0")"
export LC_ALL=C
bash source.sh | awk '
function fail(m){print m > "/dev/stderr";bad=1;exit 1}
BEGIN{n=-44}
NR==FNR{
    if(!NF || $1==";")next
    if($2!=";" || $3 in old || $3!~/^-?[0-9]+$/ || length($1)!=8 || $1~/[^a-f0-9]/)fail("bad external overlay")
    old[$3]=$4;new[$3]=$1;next
}
{
    for(i=1;i<=NF;i++){
        if(n>=672){n++;continue}
        w=$i
        if(n in old){
            if(w!=old[n])fail("stale external overlay")
            w=new[n];delete old[n]
        }
        printf "%s%s",w,((n+44)%4==3?"\n":" ");n++
    }
}
END{if(bad || length(old) || n!=1120)exit 2}
' external.patch -
cat external.hex
