#!/bin/bash
# Literal word overlays. No instruction is calculated by this script.
set -euo pipefail
cd "$(dirname "$0")"
export LC_ALL=C
case "$1" in
    reader) size=15072 ;;
    plan) size=15548 ;;
    *) exit 2 ;;
esac
{
    bash ../stream/source.sh
    if [[ $1 == plan ]]; then
        cat ../../index/native-{bind,plan,ranges,empty}.hex
    fi
    cat "$1.hex"
} | awk -v size="$size" '
 function die(s){print s > "/dev/stderr";bad=1;exit 1}
 NR==FNR {
     if(!NF || $1==";")next
     if($2!=";" || $3 in src || $3!~/^[0-9]+$/ || length($1)!=8 || $1~/[^A-Fa-f0-9]/)die("bad remote patch")
     src[$3]=$4;dst[$3]=$1;next
 }
 {
     sub(/;.*/,"");gsub(/[[:space:]]/,"")
     if(length%8 || /[^A-Fa-f0-9]/)die("incomplete source word")
     for(i=1;i<=length;i+=8){
         w=substr($0,i,8)
         if(n in src){
             if(w!=src[n])die("stale remote patch " n " saw " w)
             w=dst[n];delete src[n]
         }
         printf "%s%s",w,(n%4==3?"\n":" ");n++
     }
 }
 END{if(bad || n!=size || length(src))exit 2}
' "$1.patch" -
