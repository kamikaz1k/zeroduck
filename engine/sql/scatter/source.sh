#!/bin/bash
# Linear literal overlay for both the normal packer and the proof toolchain.
set -euo pipefail
cd "$(dirname "$0")"
export LC_ALL=C
case "$1" in
    partial) size=15088 ;;
    gather) size=15184 ;;
    ordered) size=15204 ;;
    *) exit 2 ;;
esac
{
    bash ../stream/source.sh
    if [[ $1 == ordered ]]; then
        cat gather.hex
        sed -n '/^; w816/,$p' partial.hex
    else
        cat "$1.hex"
    fi
} | awk -v size="$size" '
function fail(m){print m > "/dev/stderr";bad=1;exit 1}
NR==FNR {
    if(!NF || $1==";")next
    if($2!=";" || $3 in old || $3!~/^[0-9]+$/ || length($1)!=8 || $1~/[^a-f0-9]/)fail("bad overlay")
    old[$3]=$4;new[$3]=$1;next
}
{
    sub(/;.*/,"");gsub(/[[:space:]]/,"")
    if(length%8 || /[^A-Fa-f0-9]/)fail("expected full words")
    for(i=1;i<=length;i+=8){
        w=substr($0,i,8)
        if(n in old){
            if(w!=old[n])fail("stale scatter overlay at " n " saw " w)
            w=new[n];delete old[n]
        }
        printf "%s%s",w,(n%4==3?"\n":" ");n++
    }
}
END{if(bad || n!=size || length(old))exit 2}
' "$1.patch" -
