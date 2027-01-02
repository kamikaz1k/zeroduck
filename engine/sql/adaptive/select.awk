# Select literal words only. Both overlays share the stale-edit checks.
  function fail(why) {
    print FILENAME ":" FNR ": " why > "/dev/stderr"
    failed=1
    exit 1
  }
  NR==FNR {
    sub(/;.*/, "")
    gsub(/[[:space:]]/, "")
    if (/[^0-9a-fA-F]/ || length($0)%8) fail("expected literal words")
    for (i=1; i<=length($0); i+=8) src[n++]=substr($0,i,8)
    next
  }
  $1==";" || !NF { next }
  {
    if (NF!=5 || $2!=";" || $3!~/^[0-9]+$/ || length($1)!=8 || length($4)!=8 || $1 $4 ~ /[^0-9a-f]/)
      fail("expected replacement ; position original label")
    i=$3+0
    if (i>=n || i in touched || src[i]!=$4) fail("stale or duplicate change at " i ", got " src[i])
    touched[i]=1
    src[i]=$1
  }
  END {
    if (failed) exit 1
    if (n!=expected) fail("unexpected packed length " n)
    for (i=0; i<n; i++) printf "%s%s",src[i],(i%4==3 ? "\n" : " ")
  }
