#!/bin/bash
# Only select literal ZeroLang words. A stale byte, length, location or
# duplicate patch fails the build. Positions include the ELF header.
set -euo pipefail
cd "$(dirname "$0")"
export LC_ALL=C
edits=(group-hooks.hex hash.hex join-hooks.hex)
case ${1:-} in
  "") ;;
  --general) edits+=(general.hex) ;;
  --shared) edits+=(shared.hex) ;;
  --tiny-shared) edits+=(tiny.hex shared.hex) ;;
  --tiny) edits+=(tiny.hex) ;;
  --tiny-general) edits+=(tiny.hex general.hex) ;;
  *) exit 2 ;;
esac
(( $# <= 1 ))
{
  bash ../join/source.sh --sparse
  cat group.hex
  sed -n '/^; w48\./,/^; w68\./p' ../stream/manifest.hex
  cat retry.hex
  sed -n '/^; w176\./,$p' ../stream/groups.hex
  cat ../stream/{scratch,merge,finish,output}.hex
  cat build.hex partials.hex merge.hex wide.hex budget.hex
} | awk '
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
    if (n!=19804) fail("unexpected packed length " n)
    for (i=0; i<n; i++) printf "%s%s",src[i],(i%4==3 ? "\n" : " ")
  }
' - "${edits[@]}"
