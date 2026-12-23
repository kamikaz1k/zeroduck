#!/bin/bash
# Observe actual inherited child masks during a full scan. Check every slot.
set -euo pipefail
./pinned RegionID lt 100 ResolutionWidth + real/hits/*.parquet >/tmp/answer &
p=$!
for i in {1..100}; do
  read -r -a children <"/proc/$p/task/$p/children" || true
  if (( ${#children[@]} == 8 )); then break; fi
  sleep .002
done
[[ ${#children[@]} == 8 ]]
for child in "${children[@]}"; do taskset -pc "$child"; done >/tmp/observed
wait "$p"
cat /tmp/observed /tmp/answer
awk '{print $NF}' /tmp/observed | sort -n | cmp - <(seq 0 7)
./table RegionID lt 100 ResolutionWidth + real/hits/*.parquet | cmp - /tmp/answer
