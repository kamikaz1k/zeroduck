#!/bin/bash
# Identical to lookup except for an exit(42) after building the match table.
set -eu
cd /bench/real
probe() {
  local name=$1 expected=$2 rc=0
  shift 2
  /bench/lookup-probe "$@" >/dev/null || rc=$?
  echo "$name $rc"
  [[ $rc == "$expected" ]]
}
probe taxi 42 PULocationID lt 100 passenger_count yellow/*.parquet
probe hits 42 RegionID lt 100 ResolutionWidth hits/[0-7].parquet
probe one 42 PULocationID lt 100 cents yellow_one.parquet
probe grouped 0 PULocationID lt 100 passenger_count '#' yellow/01.parquet
probe compound 0 k ge '-2&lt7' v /bench/query-tests/lookup-9-32.parquet
probe high-cardinality 0 k ge -2 v /bench/query-tests/idbits-12.parquet
for bits in 1 9 12 16; do
  for width in 32 64; do
    probe "$bits-$width" 42 k ge -2 v "/bench/query-tests/lookup-$bits-$width.parquet"
  done
done
