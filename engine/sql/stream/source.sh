#!/bin/bash
# Apply literal word substitutions to the single-table image. PC 0 starts
# after the ELF header. No instruction, branch or length is encoded here.
set -euo pipefail
cd "$(dirname "$0")"
export LC_ALL=C
cat ../reader.hex ../frontend.hex | awk '
    function fail(why) {
        print FILENAME ":" FNR ": " why > "/dev/stderr"
        failed=1
        exit 1
    }
    NR==FNR {
        sub(/;.*/, "")
        gsub(/[[:space:]]/, "")
        if (/[^0-9a-fA-F]/ || length($0)%8) fail("expected full words")
        for (i=1; i<=length($0); i+=8) src[n++]=substr($0,i,8)
        next
    }
    $1==";" || !NF { next }
    {
        if (NF<4 || $2!=";" || $3!~/^-?[0-9]+$/ || $1~/[^0-9a-f]/ || length($1)!=8)
            fail("expected replacement ; position original")
        i=44+$3
        if (i<0 || i>=n || i in touched || src[i]!=$4) fail("stale or duplicate change at " $3)
        touched[i]=1
        src[i]=$1
    }
    END {
        if (failed) exit 1
        if (n!=14252) fail("unexpected single table source length")
        for (i=0; i<n; i++) printf "%s%s",src[i],(i%4==3 ? "\n" : " ")
    }
' - hooks.hex
cat manifest.hex groups.hex scratch.hex merge.hex finish.hex output.hex stats.hex empty.hex
