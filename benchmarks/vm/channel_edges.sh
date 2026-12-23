#!/bin/bash
# Test protocol boundaries and changes of input, type, schedule and shape.
set -euo pipefail
export LC_ALL=C HOME=/tmp
source /scripts/vm/channel_client.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp -R /inputs/session-data "$tmp/data"
(cd "$tmp/data" && sha256sum -c --quiet /inputs/session-data.sha256)
readers=(channel-{fresh,keys,small,all,edge} "$@")
for exe in "${readers[@]}"; do cp "/binset/$exe" "$tmp/"; done
sha256sum "$tmp"/channel-* ./duckdb
good=(s starts_with : % +@ "$tmp/data/a/"*.parquet)
channel_frame "${good[@]}" >"$tmp/good"
./duckdb -batch -bail -csv -noheader -c "SELECT count(DISTINCT s) FROM read_parquet('$tmp/data/a/*.parquet')" >"$tmp/answer"
printf '.\n' >>"$tmp/answer"
head -c 100 "$tmp/data/a/7.parquet" >"$tmp/cut.parquet"
check_bad() {
  local status=0
  cat "$tmp/good" - >"$tmp/problem"
  timeout 30 "$tmp/$exe" <"$tmp/problem" >"$tmp/actual" || status=$?
  [[ $status == 2 ]] && cmp -s "$tmp/actual" "$tmp/answer" ||
    { echo "bad request $exe $1 got $status"; exit 1; }
}

# A real request exactly 1 MiB long with an argument larger than a pipe.
large=(s eq : '*' +@ "$tmp/data/a/"*.parquet)
channel_size "${large[@]}"
printf -v literal '%*s' "$((1048576-channel_bytes))" ''
large[2]=":$literal"
channel_frame "${large[@]}" >"$tmp/huge"
[[ $(wc -c <"$tmp/huge") == 1048584 ]]
printf '0\n.\n' >"$tmp/zero"

for exe in "${readers[@]}"; do
  timeout 5 "$tmp/$exe" </dev/null >"$tmp/out"
  [[ ! -s "$tmp/out" ]]
  for limit in 1 2 4 7 8 9 12; do head -c "$limit" "$tmp/good" | check_bad "short-$limit"; done
  for tag in 99999999 0010485+ 01048577 00000000 0000000X x0000001 0000000/; do
    printf '%s' "$tag" | check_bad "$tag"
  done
  printf '00000001\0' | check_bad few
  printf '00000008a\0b\0c\0d!' | check_bad unterminated
  { printf '00065535'; head -c 65535 /dev/zero; } | check_bad too-many
  { channel_frame "${good[@]}" "$tmp/cut.parquet"; cat "$tmp/good"; } | check_bad truncated
  { head -c 3 "$tmp/good"; sleep 0.01; tail -c +4 "$tmp/good" | head -c 8; sleep 0.01
    tail -c +12 "$tmp/good";cat "$tmp/huge" "$tmp/good"; } |
    timeout 45 "$tmp/$exe" >"$tmp/got"
  cat "$tmp/answer" "$tmp/zero" "$tmp/answer" | cmp - "$tmp/got"
  echo "$exe split writes, maximum frame, immediate EOF, 18 terminal errors matched"
done

# Keep a single process and the paths unchanged while switching the files.
mkfifo "$tmp/request"
for which in a b; do
  for kind in distinct count pairs multi sum; do
    case $kind in
      distinct) select='count(DISTINCT s)'; tail= ;;
      count) select="'0x'||hex(s),count(*)"; tail='GROUP BY s' ;;
      pairs) select="'0x'||hex(s),count(DISTINCT n)"; tail='GROUP BY s' ;;
      multi) select="coalesce(n::VARCHAR,'NULL'),'0x'||hex(s),count(*)"; tail='GROUP BY s,n ORDER BY 3 DESC LIMIT 1' ;;
      sum) select="count(*),sum(n),count(n),min(n),max(n),sum(n)::VARCHAR||'/'||count(n)::VARCHAR"; tail= ;;
    esac
    where='s IS NOT NULL'
    if [[ $kind == sum ]]; then where='n>0 AND n<1000000000000'; fi
    ./duckdb -batch -bail -csv -noheader -c "SET threads=8; SELECT $select
      FROM read_parquet('$tmp/data/$which/*.parquet') WHERE $where $tail" | sort >"$tmp/$which-$kind"
  done
done
files=("$tmp/live/"{0..7}.parquet)
for exe in "${readers[@]}"; do
  exec {receive}< <(exec "$tmp/$exe" <"$tmp/request")
  pid=$!
  exec {send}>"$tmp/request"
  runs=0
  for which in a b a a b; do
    ln -snf "$tmp/data/$which" "$tmp/live"
    for schedule in + '^' ''; do
      for kind in distinct multi count sum pairs; do
        case $kind in
          distinct) args=(s starts_with : % "$schedule@") ;;
          count) args=(--by s s starts_with : '*' "$schedule#") ;;
          pairs) args=(--by s s starts_with : n "$schedule#d") ;;
          multi) args=(--by s s starts_with : n "$schedule#c1") ;;
          sum) args=(--and n lt 1000000000000 n gt 0 n "$schedule@") ;;
        esac
        echo "$exe $which $kind $schedule" >&2
        channel_frame "${args[@]}" "${files[@]}" >&"$send"
        channel_result >"$tmp/out"
        if [[ $kind == count || $kind == pairs ]]; then sort -s -C -t, -k2,2nr "$tmp/out";fi
        sort "$tmp/out" | cmp - "$tmp/$which-$kind"
        if ((runs==0)); then cat "/proc/$pid/maps" >"$tmp/maps"; fi
        cmp "$tmp/maps" "/proc/$pid/maps"
        if grep -qF '.parquet' "$tmp/maps";then exit 1;fi
        ((++runs))
      done
    done
  done
  exec {send}>&-
  wait "$pid"
  exec {receive}<&-
  echo "$exe $runs mixed answers from one address space checked against DuckDB"
done
