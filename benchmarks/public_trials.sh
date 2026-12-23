#!/bin/bash
set -euo pipefail
export HOME=/tmp LC_ALL=C
cd /bench/real
db=/bench/duckdb
bin=/bench/table
$db -version >&2
sha256sum "$bin" "$db" >&2
echo case,engine,run,ms
# Verify the original files individually, checking original wide files too.
inputs=(fhv/*.parquet yellow/*.parquet hits/[0-7].parquet)
if [[ ${1:-} == full ]]; then
  inputs=(hits/*.parquet)
  [[ ${#inputs[@]} == 100 ]]
fi
for f in "${inputs[@]}"; do
  key=PUlocationID; val=DOlocationID
  case $f in
    yellow/*) key=PULocationID; val=passenger_count ;;
    hits/*) key=RegionID; val=ResolutionWidth ;;
  esac
  status=0
  timeout 10 "$bin" "$key" lt 100 "$val" "$f" >/tmp/got || status=$?
  [[ $status == 0 ]]
  "$db" -csv -noheader -nullvalue NULL -c "SELECT count(*),sum($val),count($val) FROM '$f' WHERE $key<100" | cmp - /tmp/got
  echo "original $f exit=$status" >&2
done
trial() {
  local name=$1 path=$2 key=$3 val=$4 op=$5 value=$6 pred=$7 mode=$8
  local files=( $path ) params=("$key" "$op" "$value" "$val")
  local cols="count(*),sum($val),count($val)" suffix=''
  if [[ $mode == group ]]; then
    cols="$key,$cols,min($val),max($val),sum($val)::varchar||'/'||count($val)::varchar"
    suffix=" GROUP BY 1 ORDER BY 1 NULLS LAST"
  fi
  local sql="SELECT $cols FROM '$path' WHERE $pred$suffix"
  echo "query $name $sql" >&2
  "$db" -csv -noheader -nullvalue NULL -c "SET threads=1; $sql" >/tmp/ref
  echo "result $name $(wc -l </tmp/ref) $(head -1 /tmp/ref) $(sha256sum /tmp/ref)" >&2
  # Confirm projection semantics against the original shards outside timing.
  case $name in
    yellow*) source="SELECT PULocationID,round(fare_amount*100)::BIGINT cents FROM 'yellow/*.parquet'" ;;
    hits*) source="SELECT RegionID,ResolutionWidth::INTEGER width_px FROM 'hits/[0-7].parquet'" ;;
    *) source='' ;;
  esac
  if [[ -n $source ]]; then
    "$db" -csv -noheader -nullvalue NULL -c "SELECT $cols FROM ($source) WHERE $pred$suffix" | cmp - /tmp/ref
  fi
  # Validate before timing, then check every measured result as well.
  for r in {0..7}; do
    order=(1 8)
    if ((r%2)); then order=(8 1); fi
    for n in "${order[@]}"; do
      args=("${params[@]}")
      flag=''
      if [[ $n == 8 ]]; then flag=+; fi
      if [[ $mode == group ]]; then flag+='#'; fi
      if [[ -n $flag ]]; then args+=("$flag"); fi
      start=$EPOCHREALTIME
      "$bin" "${args[@]}" "${files[@]}" >/tmp/got
      end=$EPOCHREALTIME
      cmp /tmp/ref /tmp/got
      echo "$name,zero$n,$r,$((10#${end/./}-10#${start/./}))" | awk -F, '{printf "%s,%s,%s,%.3f\n",$1,$2,$3,$4/1000}'
    done
  done
  for n in 1 8; do
    {
      echo "SET threads=$n;"
      echo "SELECT current_setting('threads');"
      echo '.timer on'
      for r in {0..7}; do echo "$sql;"; done
    } | "$db" -batch -csv -noheader -nullvalue NULL >/tmp/db 2>&1
    [[ $(head -1 /tmp/db) == "$n" ]]
    grep -v '^Run Time' /tmp/db | tail -n +2 >/tmp/got
    for r in {0..7}; do cat /tmp/ref; done | cmp - /tmp/got
    awk -v name="$name" -v n="$n" '/^Run Time/ {printf "%s,duck%s,%d,%.3f\n",name,n,i++,$5*1000} END {if(i!=8)exit 1}' /tmp/db
  done
}
if [[ ${1:-} == varied ]]; then
  trial sparse 'yellow/*.parquet' PULocationID passenger_count eq 132 'PULocationID=132' group
  trial dense 'fhv/*.parquet' PUlocationID DOlocationID ge 10 'PUlocationID>=10' group
  trial uneven 'yellow/0[1-5].parquet' PULocationID passenger_count ge 200 'PULocationID>=200' scan
  trial different 'hits/[0-7].parquet' ResolutionWidth RegionID ge 1440 'ResolutionWidth>=1440' scan
  exit 0
fi
if [[ ${1:-} == full ]]; then
  for mode in scan group; do
    trial click_$mode 'hits/*.parquet' RegionID ResolutionWidth lt 100 'RegionID<100' "$mode"
  done
  exit 0
fi
for mode in scan group; do
  trial taxi_$mode 'yellow/*.parquet' PULocationID passenger_count lt 100 'PULocationID<100' "$mode"
  trial original_$mode 'hits/[0-7].parquet' RegionID ResolutionWidth lt 100 'RegionID<100' "$mode"
  trial fhv_$mode 'fhv/*.parquet' PUlocationID DOlocationID lt 100 'PUlocationID<100' "$mode"
  trial yellow_$mode 'yellow_narrow/*.parquet' PULocationID cents lt 100 'PULocationID<100' "$mode"
  trial hits_$mode 'hits_narrow/*.parquet' RegionID width_px lt 100 'RegionID<100' "$mode"
done
trial fhv_time 'fhv/*.parquet' pickup_datetime DOlocationID ge 1719792000000000 "pickup_datetime>=TIMESTAMP '2024-07-01'" scan
trial fhv_null 'fhv/*.parquet' PUlocationID DOlocationID nu 0 'PUlocationID IS NULL' scan
trial yellow_one yellow_one.parquet PULocationID cents lt 100 'PULocationID<100' scan
trial hits_one hits_one.parquet RegionID width_px lt 100 'RegionID<100' scan
