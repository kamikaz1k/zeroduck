#!/bin/bash
# Sample anonymous pages separately from timings. Each query uses one process.
set -euo pipefail
cd /bench/real
echo case,engine,round,max_anon_kib,samples
for name in taxi hits; do
  if [[ $name == taxi ]]; then args=(PULocationID lt 100 passenger_count '#' yellow/*.parquet)
  else args=(RegionID lt 100 ResolutionWidth '#' hits/[0-7].parquet); fi
  /bench/control-v12 "${args[@]}" >/tmp/ref
  for n in 1 2 3; do
    for bin in control-v12 table; do
      /bench/$bin "${args[@]}" >/tmp/out &
      pid=$!
      peak=0
      samples=0
      while [[ -r /proc/$pid/status ]]; do
        while read -r k v rest; do
          if [[ $k == RssAnon: ]]; then
            samples=$((samples+1))
            if ((v>peak)); then peak=$v; fi
            break
          fi
        done 2>/dev/null </proc/$pid/status || true
        sleep .002
      done
      wait "$pid"
      cmp /tmp/out /tmp/ref
      (( samples>0 ))
      echo "$name,$bin,$n,$peak,$samples"
    done
  done
done
