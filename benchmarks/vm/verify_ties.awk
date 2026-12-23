# Inputs are the sorted count oracle and candidate. The complete row
# is a string. In particular, 64-bit keys must never become awk numbers.
BEGIN { FS = "," }
NR == FNR {
    if (FNR > 1 && prev < $NF+0) bad = 1
    prev = $NF+0
    allowed["row:" $0] = 1
    expected[FNR] = $NF
    rows = FNR
    next
}
{
    id = "row:" $0
    if (!allowed[id] || seen[id]++ || ("n:" $NF) != ("n:" expected[FNR])) bad = 1
    actual = FNR
}
END {
    # A capped oracle needs evidence it contains every row tied at K.
    if (cap && rows == cap && expected[k]+0 <= expected[cap]+0) bad = 1
    exit (bad || !rows || actual != (rows < k ? rows : k))
}
