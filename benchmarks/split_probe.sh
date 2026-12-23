#!/bin/bash
# Diagnostic binary exits 42 as soon as the long-run split would be taken.
set -eu
cd /bench/real
probe() {
  name=$1
  shift
  rc=0
  "/bench/${PROBE:-split-probe}" "$@" >/dev/null || rc=$?
  [[ $rc == 0 || $rc == 42 ]]
  echo "$name $rc"
}
probe taxi PULocationID lt 100 passenger_count yellow/*.parquet
probe hits RegionID lt 100 ResolutionWidth hits/[0-7].parquet
probe dense PUlocationID ge 10 DOlocationID fhv/*.parquet
probe one PULocationID lt 100 cents yellow_one.parquet
probe synthetic k ge -2 v /bench/query-tests/idbits-12.parquet
