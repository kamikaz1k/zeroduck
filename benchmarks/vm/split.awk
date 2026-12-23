# Clang 14, only the char* buffer specialization. Keep both loads before stores.
/^_ZN13duckdb_snappy20DecompressBranchlessIPc.*:/ { active=1 }
/^[[:space:]]*\.size/ { active=0 }
active && $1 == "ldp" && $2 ~ /^q/ {
    if ($0 !~ /^\tldp\tq[0-9]+, q[0-9]+, \[x[0-9]+(, #32)?\]$/) exit 1
    base=$4
    gsub(/[^x0-9]/, "", base)
    off=(NF==5 ? 32 : 0)
    printf "\tldr\t%s [%s, #%d]\n\tldr\t%s [%s, #%d]\n", $2,base,off,$3,base,off+16
    ++n
    next
}
{ print }
END { if (n!=14) exit 2 }
