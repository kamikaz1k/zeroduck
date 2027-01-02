#!/bin/bash
# Reuse the reader's Zstandard decoder. Only select literal words. The
# branch replacements below are hand-authored for the compact layout.
# tests/sql/analytics_layout.py checks every edge against the original.
set -euo pipefail
cd "$(dirname "$0")"
export LC_ALL=C
cat exec.hex
bash ../join/source.sh --text | awk '
BEGIN {
    # Single-table reader indices after its 176-byte SQL ELF header.
    # Failure exits immediately with status 2, including a bad frame end.
    w[3274]="92f5ff17"
    w[3477]="a1020014"; w[3486]="a5020014"
    w[3493]="b9020014"; w[3510]="c0020014"
    w[3940]="52000014"
    w[4072]="02a2ff54"; w[4075]="0bfeff97"; w[4079]="07feff97"
    w[4083]="03feff97"; w[4087]="fffdff97"; w[4095]="289fff54"
    w[4193]="49ffff17"; w[4195]="62ffff17"
    w[4260]="68eeff54"; w[4269]="5afdff17"; w[4270]="2fabffb4"
    w[4271]="54fdff17"; w[4283]="55fdff17"; w[4285]="e3a9ff54"
    w[4287]="a3a9ff54"; w[4297]="47fdff17"
    w[4305]="c38cff54"; w[4322]="c2fcff17"; w[4330]="4fa7ffb5"
    w[4331]="40fcff17"; w[4634]="e5fdff17"
}
{
    for (i=1; i<=NF; i++) {
        if (n>=44+3176 && n<44+4635) src[n-44]=$i
        n++
    }
}
function copy_words(lo,hi,  j) {
    for (j=lo; j<hi; j++) print (j in w ? w[j] : src[j])
}
END {
    if (n != 18551) exit 2
    print "; @2588 Zstandard with a private 256 KiB stack, input x0..x6"
    copy_words(3176,3762)
    print "; @3174 Codec dispatch from 515. Both return the exact output span."
    print "9f0400f1 a1b6ff54 42f4ff17 1f2003d5"
    print "; @3178 Huffman literals and weights"
    copy_words(3766,4010)
    print "; @3422 Long literal run"
    copy_words(4623,4635)
    print "; @3434 Four Huffman streams"
    copy_words(4068,4196)
    print "; @3562 Literal and match copies, sequence updates"
    copy_words(4259,4332)
}'
cat keys.hex
cat long.hex
cat runs.hex
cat predicates.hex
cat lookup.hex
cat overflow.hex
cat consolidate.hex
cat fields.hex
cat width.hex
