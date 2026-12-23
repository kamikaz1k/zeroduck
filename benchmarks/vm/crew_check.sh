#!/bin/bash
# Count the launched producers in separate copies of each reader.
set -euo pipefail
export LC_ALL=C HOME=/tmp
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp /inputs/share/* "$tmp/"
(cd "$tmp" && sha256sum -c --quiet /inputs/share.sha256)
readers=(crew-four crew-six direct-index-next crew-count4 crew-count6 crew-count8)
for name in "${readers[@]}"; do
  cp "/binset/$name" "$tmp/"
  sha256sum "$tmp/$name"
done
sha256sum ./duckdb
# Include one intentionally repeated path and a different final file.
names=(tiny checked pad tiny sparse pad first middle pad pad dict v2 tiny last raw)
ok=0; stops=0
for n in 1 2 3 4 5 6 7 8 9 15; do
  files=()
  for name in "${names[@]:0:n}"; do files+=("$tmp/$name.parquet"); done
  printf -v paths "'%s'," "${files[@]}"
  from="FROM read_parquet([${paths%,}]) WHERE k<>''::BLOB"
  for item in sum bytes users composite; do
    case $item in
      sum) query=(k ne : n); mode=@
        sql="SELECT count(*),sum(n),count(n),min(n),max(n),sum(n)::VARCHAR||'/'||count(n)::VARCHAR $from" ;;
      bytes) query=(k ne : %); mode=@; sql="SELECT count(DISTINCT k) $from" ;;
      users) query=(--by k k ne : n); mode='#d'
        sql="SELECT '0x'||hex(k),count(DISTINCT n) $from GROUP BY k" ;;
      composite) query=(--by k k ne : n); mode='#c64'
        sql="SELECT coalesce(n::VARCHAR,'NULL'),'0x'||hex(k),count(*) $from GROUP BY k,n" ;;
    esac
    ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql;" | sort >"$tmp/ref"
    [[ -s $tmp/ref ]]
    for sched in + '^'; do
      for name in "${readers[@]}"; do
        echo "$n files $item $sched $name" >&2
        timeout 60 "$tmp/$name" "${query[@]}" "$sched$mode" "${files[@]}" >"$tmp/out"
        sort "$tmp/out" | cmp "$tmp/ref" -
        ok=$((ok+1))
        if [[ $n == 4 || $n == 6 || $n == 8 ]]; then
          code=0
          timeout 60 "$tmp/$name" "${query[@]}" "$sched$mode" "${files[@]}" "$tmp/damaged.parquet" >"$tmp/out" || code=$?
          [[ $code == 2 && ! -s $tmp/out ]]
          stops=$((stops+1))
        fi
      done
    done
    echo "$n $item $(sha256sum <"$tmp/ref")"
  done
done
((ok==480 && stops==144))
echo "$ok exact results and $stops late rejections, including all launch guards"
