#!/bin/bash
# Observe worker scratch mappings between successful child exit and teardown.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
source /scripts/vm/alternate_cases.sh
source /scripts/vm/channel_client.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
[[ $(getconf PAGESIZE) == 4096 ]]
cp /binset/channel-areas "$tmp/"
sha256sum "$tmp/channel-areas" ./duckdb >&2
echo 'case,trial,mapping,offset_mib,pages,high_page'
for profile_item in "$@"; do
  if [[ $profile_item == check-* ]]; then alternate_setup "$profile_item"; else scan_setup "$profile_item"; fi
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/ref"
  if ((rank_field));then canonicalize_rank "$tmp/ref"; fi
  echo "$profile_item $(sha256sum <"$tmp/ref")" >&2
  channel_frame "${args[@]}" >"$tmp/frame"
  for ((trial=1;trial<=${REPEATS:-2};trial++)); do
    timeout 120 "$tmp/channel-areas" <"$tmp/frame" >"$tmp/all" 2>"$tmp/vec" ||
      { echo "failed $profile_item $trial, $(wc -c <"$tmp/vec") residency bytes" >&2; exit 1; }
    [[ $(tail -1 "$tmp/all") == . ]]
    sed '$d' "$tmp/all" >"$tmp/result"
    if ((rank_field));then canonicalize_rank "$tmp/result"; fi
    cmp "$tmp/ref" "$tmp/result" >&2
    count=$(wc -c <"$tmp/vec")
    ((count%167936==0 && count<=167936*32768))
    echo "$profile_item,$trial,0,0,$((count/167936)),0"
    # Only the low bit is defined. Emit nonempty 1 MiB bins with a one-based high water mark.
    od -An -tu1 -v "$tmp/vec" | awk -v n="$count" -v prefix="$profile_item,$trial," '
      BEGIN {p=hits=last=0}
      {for(i=1;i<=NF;i++) {
        if ($i%2) {hits++; last=p%256+1}
        if (p%256==255) {
          if(hits) print prefix (int(p/167936)+1) "," int(p/256)%656 "," hits "," last
          hits=last=0
        }
        p++
      }}
      END {if(p!=n || p%167936) exit 1}'
  done
done
