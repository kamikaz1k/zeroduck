#!/bin/bash
set -euo pipefail
queries=(time scan group null)
if [[ ${2:-} == prejoin ]]; then queries=(taxigroup sparse hitsgroup dense); fi
if [[ ${2:-} == varied ]]; then queries=(taxi taxigroup hits hitsgroup); fi
if [[ ${2:-} == selectivity ]]; then queries=(sparse dense); fi
for q in "${queries[@]}"; do
  files=(real/fhv/*.parquet)
  case $q in
    sparse) args=(PULocationID eq 132 passenger_count "#"); files=(real/yellow/*.parquet) ;;
    dense) args=(PUlocationID ge 10 DOlocationID "#") ;;
    taxi*) args=(PULocationID lt 100 passenger_count); files=(real/yellow/*.parquet) ;;
    hits*) args=(RegionID lt 100 ResolutionWidth); files=(real/hits/[0-7].parquet) ;;
    time) args=(pickup_datetime ge 1719792000000000 DOlocationID) ;;
    scan) args=(PUlocationID lt 100 DOlocationID) ;;
    group) args=(PUlocationID lt 100 DOlocationID '#') ;;
    null) args=(PUlocationID nu 0 DOlocationID) ;;
  esac
  if [[ $q == taxigroup || $q == hitsgroup ]]; then args+=('#'); fi
  "./control-$1" "${args[@]}" "${files[@]}" >/tmp/ref
  for n in {1..5}; do
    "./profile-$1" "${args[@]}" "${files[@]}" >/tmp/out 2>>"/tmp/$q"
    cmp /tmp/out /tmp/ref
  done
  test -s "/tmp/$q"
  echo "$q"
  od -An -v -tu8 -w8 "/tmp/$q"
done
