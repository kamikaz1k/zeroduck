#!/bin/bash
# Sample Linux per-process counters. These passes are separate from timing.
set -euo pipefail
cd /bench/real
echo case,engine,round,minor,major,peak_anon_kib,samples
for name in taxi hits one; do
  case $name in
    taxi) args=(PULocationID lt 100 passenger_count yellow/*.parquet) ;;
    hits) args=(RegionID lt 100 ResolutionWidth hits/[0-7].parquet) ;;
    one) args=(PULocationID lt 100 cents yellow_one.parquet) ;;
  esac
  /bench/control-v13 "${args[@]}" >/tmp/ref
  for n in 1 2 3; do
    for bin in control-v13 lookup inline; do
      /bench/$bin "${args[@]}" >/tmp/out &
      pid=$!
      minor=0 major=0 peak=0 samples=0
      while [[ -r /proc/$pid/stat ]]; do
        if read -ra fields 2>/dev/null </proc/$pid/stat; then
          minor=${fields[9]}
          major=${fields[11]}
        else break; fi
        while read -r key value rest; do
          if [[ $key == RssAnon: ]]; then
            samples=$((samples+1))
            if ((value>peak)); then peak=$value; fi
            break
          fi
        done 2>/dev/null </proc/$pid/status || true
        sleep .001
      done
      wait "$pid"
      cmp /tmp/out /tmp/ref
      ((samples>0))
      echo "$name,$bin,$n,$minor,$major,$peak,$samples"
    done
  done
done
