#!/bin/bash
# The hinted allocation can contain old data, all zeroes or a mix.
# Validate cleanup after frame processing and outside the timed work.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/alternate_cases.sh
source /scripts/vm/channel_client.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
readers=(channel-{fresh,keys,free,hard,miss})
for exe in "${readers[@]}" channel-{seen,err}; do cp "/binset/$exe" "$tmp/"; done
sha256sum "$tmp"/channel-* ./duckdb >&2
mkfifo "$tmp/request"
for name in check-campaign check-titles check-original check-ip check-prefix; do
  alternate_setup "$name"
  channel_frame "${args[@]}" >"$tmp/frame-$name"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/$name"
  [[ $(wc -l <"$tmp/$name") == 1 ]]
  sha256sum "$tmp/$name" >&2
done
for exe in channel-{seen,err}; do
  status=0
  timeout 45 "$tmp/$exe" <"$tmp/frame-check-original" >"$tmp/out" || status=$?
  # The child wrote the full row. The coordinator exited before the dot.
  [[ $status == 2 ]]
  cmp "$tmp/out" "$tmp/check-original"
  echo "$exe reached the expected advice result" >&2
done
echo 'reader,pass,case,rss_kib,anonymous_kib,lazy_kib'
for exe in "${readers[@]}"; do
  exec {receive}< <(exec "$tmp/$exe" <"$tmp/request")
  pid=$!
  exec {send}>"$tmp/request"
  for pass in 1 2; do
    for name in check-original check-campaign check-titles check-prefix check-ip check-original; do
      cat "$tmp/frame-$name" >&"$send"
      channel_result >"$tmp/out"
      cmp "$tmp/$name" "$tmp/out"
      if grep -qF '.parquet' "/proc/$pid/maps"; then exit 1; fi
      read -r resident anon lazy < <(awk '
        $1=="Rss:" {rss+=$2} $1=="Anonymous:" {anon+=$2}
        $1=="LazyFree:" {lazy+=$2;seen=1}
        END{if (!seen || !rss) exit 1; print rss,anon+0,lazy+0}
      ' "/proc/$pid/smaps")
      echo "$exe,$pass,$name,$resident,$anon,$lazy"
    done
  done
  exec {send}>&-
  wait "$pid"
  exec {receive}<&-
  echo "$exe 12 responses checked against DuckDB" >&2
done
