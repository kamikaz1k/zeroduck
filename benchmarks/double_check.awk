# Only sums and means allow rounding differences. Input is numeric taxi CSV.
function absval(v) {return v < 0 ? -v : v}
NR==FNR {rows[FNR]=$0; n=FNR; next}
{
    size=split(rows[FNR],a,",")
    if (size!=NF || (size!=grouped+6 && size!=grouped+11)) exit 2
    for (i=1;i<=NF;i++) {
        if (a[i]=="NULL" || $i=="NULL") {if (a[i]!=$i) exit 3; continue}
        if ($i !~ /^-?[0-9]+([.][0-9]+)?([eE][+-]?[0-9]+)?$/ || a[i] !~ /^-?[0-9]+([.][0-9]+)?([eE][+-]?[0-9]+)?$/) exit 4
        col=i-grouped
        relaxed=(col==2 || col==6 || col==7 || col==11)
        if (absval($i-a[i]) > (relaxed ? 1e-10*(1+absval(a[i])) : 0)) {
            print "Mismatch",FNR,i,a[i],$i >"/dev/stderr"; exit 5
        }
    }
}
END {if (n!=FNR || !n || NR!=2*n) exit 6}
