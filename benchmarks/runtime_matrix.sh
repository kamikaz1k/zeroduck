#!/bin/bash
# Run one guest at a time. Reverse both case and environment order for block two.
set -euo pipefail
out=$1
docker_name=$2
apple_name=$3
guest() {
  local rt=$1
  shift
  if [[ $rt == apple ]]; then
    container exec "$apple_name" taskset -c 0-7 bash "$@"
  else
    docker exec "$docker_name" taskset -c 0-7 bash "$@"
  fi
}
for rt in docker apple; do
  grep -q 'All 124 staged files verified' "$out/$rt-stage.log"
done
measure() {
  local rt=${1%-*} where=${1#*-} block=$2 job=$3 run
  run=$out/$1-$block
  echo "$(date -u +%FT%TZ) $1 $block $job $(uptime)" >>"$out/order.log"
  guest "$rt" /scripts/runtime_guest.sh "$where" "$block" "$job" >"$run.csv" 2>"$run.log"
  echo "Finished $run"
}
for env in docker-host apple-host apple-local docker-local; do measure "$env" 1 time; done
for env in docker-local apple-local apple-host docker-host; do measure "$env" 2 time; done
for env in apple-host docker-host docker-local apple-local; do measure "$env" 3 memory; done
