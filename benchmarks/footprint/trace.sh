#!/bin/bash
# Count user-mode ARM64 dispatches. Native benchmarks run separately.
set -euo pipefail
ulimit -c 0
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/sql/joins/inputs.sh
tmp=$1
pass=$2
shift 2
[[ $PWD == /store/parquet && $pass =~ ^[0-9]+$ && $(nproc) == 8 ]]
reader=$tmp/reader
qemu=$tmp/usr/bin/qemu-aarch64
plugin=$tmp/count.so
export LD_LIBRARY_PATH=$tmp/usr/lib/aarch64-linux-gnu
run=("$qemu" -cpu neoverse-n1)
dest=$tmp/p$pass
mkdir "$dest"
for tag in "$@"; do
  echo "Trace $pass $tag" >&2
  dim='' bind=''
  if [[ $tag == join-* ]]; then
    name=${tag#join-}
    IFS=$'\t' read -r _ kind build sql < <(awk -F'\t' -v n="$name" '$1==n' /scripts/sql/joins/cases.tsv)
    join_input_files "$tmp" "$kind" "$build"
    dim=$dimension
    printf -v paths "'%s'," "${files[@]}"
    bind="CREATE TEMP VIEW t AS SELECT * FROM read_parquet([${paths%,}]); CREATE TEMP VIEW d AS SELECT * FROM read_parquet('$dim');"
    answer=$(awk -v n="$name" '$1==n{print $2}' /scripts/sql/joins/answers.txt)
  else
    IFS=$'\t' read -r _ sql paths < <(awk -F'\t' -v n="$tag" '$1==n' /scripts/results/sql/archive.tsv)
    read -ra files <<<"$paths"
    answer=$(awk -v n="$tag" '$1==n{print $2}' /scripts/sql/cases.tsv)
  fi
  [[ $answer =~ ^[0-9a-f]{64}$ && $sql == SELECT*';' ]]
  printf '%s' "$sql" >"$dest/$tag.sql"
  printf '%s\n' "${files[@]}" "$dim" | sed "s|^$tmp/||" >"$dest/$tag.files"
  root=$dest/$tag
  "${run[@]}" -plugin "$plugin,first=4194304,last=4276880,out=$root.sql.csv,mode=full" \
    "$reader" --sql "$sql" '' "$dim" "${files[@]}" >"$root.sql.answer"
  {
    printf "SET threads=8; %s SELECT current_setting('threads');\n" "$bind"
    printf ".once %s/warm\n%s\n" "$tmp" "$sql"
    printf ".print %0612d\n.once %s.duck.answer\n%s\n.print %0726d\n.quit\n" 0 "$root" "$sql" 0
  } | "${run[@]}" -plugin "$plugin,first=12249896,last=58544304,out=$root.duck.csv,mode=window" \
    ./duckdb -no-init -bail -batch -csv -noheader -nullvalue NULL >"$tmp/markers"
  [[ $(awk 'NR==1{print $0} NR>1{print length}' "$tmp/markers" | xargs) == '8 612 726' ]]
  cmp "$tmp/warm" "$root.sql.answer"
  cmp "$root.duck.answer" "$root.sql.answer"
  [[ $(sha256sum <"$root.sql.answer" | cut -d' ' -f1) == "$answer" ]]
  for engine in sql duck; do
    awk -F, -v name="$tag" -v e="$engine" '
      $1=="worker" { workers++;n+=$3 } $1=="outside" { o=$3 }
      $1=="pc" { m+=$3;p++ }
      END { if (!p||!m||n!=m+o||(e=="sql"&&o!=0)) exit 1
            printf "%s %s tasks=%d main_PCs=%d main=%.0f all=%.0f\n", name,e,workers,p,m,n }' \
      "$root.$engine.csv"
  done
done
