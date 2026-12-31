#!/bin/bash
# Reuse the complete, reviewed routing image. Replace only literal words.
set -euo pipefail
cd "$(dirname "$0")"
export LC_ALL=C
awk '
function fail(m){print m > "/dev/stderr";bad=1;exit 1}
BEGIN{n=-44}
NR==FNR{
    if(!NF || $1==";")next
    if($2!=";" || $3 in old || $3!~/^-?[0-9]+$/ || length($1)!=8 || $1~/[^a-f0-9]/)fail("bad overlay")
    old[$3]=$4;new[$3]=$1;next
}
{
    sub(/;.*/,"");gsub(/[[:space:]]/,"")
    if(length%8 || /[^A-Fa-f0-9]/)fail("expected full words")
    for(i=1;i<=length;i+=8){
        w=substr($0,i,8)
        if(n in old){
            if(w!=old[n])fail("stale relations overlay")
            w=new[n];delete old[n]
        }
        printf "%s%s",w,(n%4==3?"\n":" ");n++
    }
}
END{if(bad || length(old))exit 2}
' relations.patch route.hex relations.hex
