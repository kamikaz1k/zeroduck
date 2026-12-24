#!/bin/bash
# Same single-table queries on the frozen pre-join build.
set -euo pipefail
tmp=$1
export LD_LIBRARY_PATH=$tmp/usr/lib/aarch64-linux-gnu LC_ALL=C
cp /binset/sql-release "$tmp/old"
sha256sum "$tmp/old"
for pass in 1 2; do
  dest=$tmp/p$pass
  for tag in taxi lineitem adcount URL; do
    base=$dest/$tag
    statement=$(cat "$base.sql")
    mapfile -t inputs <"$base.files"
    [[ -z ${inputs[-1]} ]]
    unset 'inputs[-1]'
    "$tmp/usr/bin/qemu-aarch64" -cpu neoverse-n1 \
      -plugin "$tmp/count.so,first=4194304,last=4251312,out=$base.old.csv,mode=full" \
      "$tmp/old" --sql "$statement" '' '' "${inputs[@]}" >"$base.old.answer"
    cmp "$base.old.answer" "$base.sql.answer"
    awk -F, -v query="$tag" -v pass="$pass" '$1=="pc"{a[FILENAME]+=$3}
       END{printf "%s trial %d old %.0f new %.0f delta %.0f\n", query,pass,a[ARGV[1]],a[ARGV[2]],a[ARGV[2]]-a[ARGV[1]]}' \
       "$base.old.csv" "$base.sql.csv"
  done
done
