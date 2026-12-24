# Select whole words from the frozen buffered source, substituting only
# literal, hand-written hex. No machine instruction or offset is computed.
# The names in comments always refer to the old source, even after cuts.
BEGIN {
    start["h"]=0; start["r"]=44; start["s"]=12204; start["j"]=14252; start["k"]=15276
    count["h"]=44; count["r"]=12160; count["s"]=2048; count["j"]=1024; count["k"]=5368
}
function bad(msg) {
    print FILENAME ":" FNR ": " msg > "/dev/stderr"
    failed=1
    exit 1
}
function word(section, pos,    i) {
    if (!(section in start) || pos !~ /^[0-9]+$/ || pos+0>=count[section]) bad("bad source position")
    i=start[section]+pos
    if (i in change) bad("overlapping source edits")
    return i
}
NR==FNR {
    sub(/;.*/, "")
    gsub(/[[:space:]]/, "")
    if (/[^0-9a-fA-F]/ || length($0)%8) bad("bad control word")
    for (i=1; i<=length($0); i+=8) src[n++]=substr($0,i,8)
    next
}
$1==";" && $2=="omit" {
    if (NF<4) bad("empty omission")
    for (i=4; i<=NF; i++) {
        if ($i !~ /^[0-9]+(-[0-9]+)?$/) bad("expected an index or half-open range")
        last=split($i, span, "-")==1 ? span[1]+1 : span[2]+0
        if (span[1]+0>=last) bad("empty range")
        for (j=span[1]+0; j<last; j++) change[word($3,j)]=""
    }
    next
}
$1==";" || !NF { next }
{
    # One source index per raw word, e.g. 12345678 9abcdef0 ; k 1 4
    m=(NF-2)/2
    if (m!=int(m) || m<1 || $(m+1)!=";") bad("missing word index")
    for (i=1; i<=m; i++) {
        if ($i ~ /[^0-9a-f]/ || length($i)!=8) bad("expected four bytes")
        change[word($(m+2),$(m+2+i))]=$i
    }
}
END {
    if (failed) exit 1
    if (n!=20644) bad("unexpected buffered source length")
    for (i=0; i<n; i++) {
        chunk=(i in change ? change[i] : src[i])
        if (chunk!="") printf "%s%s",chunk,(++out%4 ? " " : "\n")
    }
    if (out%4) print ""
}
