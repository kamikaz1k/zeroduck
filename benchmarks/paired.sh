#!/bin/bash
# Alternate a resident DuckDB CLI with a new ZeroLang process. Input
# identifiers and predicates below are fixed, not supplied by a user.
set -euo pipefail
export HOME=/tmp LC_ALL=C
cd /bench/real
variants=(control-v10 wide table duck)
if [[ ${1:-} == cache* ]]; then
  variants=(control-v12 aligned compact batch duck)
  if [[ $1 == cache-lookup ]]; then variants=(control-v13 lookup duck); fi
  if [[ $1 == cache-lookup-inline ]]; then variants=(control-v13 inline duck); fi
  if [[ $1 == cache-lookup-repeat ]]; then variants=(lookup control-v13 duck); fi
  if [[ $1 == cache-prejoin ]]; then variants=(control-v13 group-loop duck); fi
  if [[ $1 == cache-prejoin-final ]]; then variants=(control-v13 table duck); fi
  if [[ $1 == cache-claims ]]; then variants=(control-v14 table duck); fi
  if [[ $1 == cache-window ]]; then variants=(compact window duck); fi
  if [[ $1 == cache-affinity ]]; then variants=(table pinned duck); fi
  if [[ $1 == cache-final ]]; then variants=(control-v12 table duck); fi
  for variant in "${variants[@]}"; do
    if [[ $variant != duck ]]; then sha256sum "/bench/$variant" >&2; fi
  done
  sha256sum /bench/duckdb >&2
else
  sha256sum /bench/{control-v10,wide,table,duckdb} >&2
fi
echo case,engine,run,ms
pair() {
  local name=$1 key=$2 op=$3 val=$4 measure=$5
  shift
  local args=("$@") threads=1 cols="count(*),sum($measure),count($measure)" suffix='' pred
  shift 4
  if [[ $1 == +* ]]; then threads=8; fi
  if [[ $1 == *'#' ]]; then
    cols="$key,$cols,min($measure),max($measure),sum($measure)::varchar||'/'||count($measure)::varchar"
    suffix=" GROUP BY 1 ORDER BY 1 NULLS LAST"
  fi
  if [[ $1 == +* || $1 == '#' ]]; then shift; fi
  case $op in
    ge) pred="$key>=$val" ;;
    lt) pred="$key<$val" ;;
    eq) pred="$key=$val" ;;
    nu) pred="$key IS NULL" ;;
    *) exit 1 ;;
  esac
  if [[ $key == pickup_datetime ]]; then pred="$key>=TIMESTAMP '2024-07-01'"; fi
  local paths sql
  printf -v paths "'%s'," "$@"
  sql="SELECT $cols FROM read_parquet([${paths%,}],hive_partitioning=false) WHERE $pred$suffix;"
  echo "$name $threads $sql" >&2
  "/bench/${variants[0]}" "${args[@]}" >/tmp/ref
  coproc RESIDENT { stdbuf -oL -eL /bench/duckdb -batch -csv -noheader -nullvalue NULL 2>&1; }
  local pid=$RESIDENT_PID input=${RESIDENT[1]} output=${RESIDENT[0]}
  printf "SET threads=%s;\nSELECT current_setting('threads');\n.timer on\n" "$threads" >&"$input"
  read -r -t 30 answer <&"$output"
  [[ $answer == "$threads" ]]
  for r in {0..7}; do
    order=("${variants[@]}")
    if ((r%2)); then
      order=()
      for ((j=${#variants[@]}-1;j>=0;j--)); do order+=("${variants[j]}"); done
    fi
    for bin in "${order[@]}"; do
      if [[ $bin == duck ]]; then
        printf '%s\n.print DONE\n' "$sql" >&"$input"
        timer=''
        while IFS= read -r -t 60 line <&"$output"; do
          case $line in
            DONE) break ;;
            'Run Time'*) timer=$line ;;
            *) echo "$line" ;;
          esac
        done >/tmp/trial
        [[ $line == DONE && -n $timer ]]
        awk -v key="$name" -v r="$r" '{printf "%s,duck,%d,%.3f\n",key,r,$5*1000}' <<<"$timer"
      else
        trial_args=("${args[@]}")
        if [[ $bin == table && ( $name == sf*-skew* || $name == claims-* ) ]]; then
          trial_args[4]="^${args[4]#+}"
        fi
        start=$EPOCHREALTIME
        "/bench/$bin" "${trial_args[@]}" >/tmp/trial
        end=$EPOCHREALTIME
        printf '%s,%s,%d,%d\n' "$name" "$bin" "$r" "$((10#${end/./}-10#${start/./}))" | awk -F, '{printf "%s,%s,%s,%.3f\n",$1,$2,$3,$4/1000}'
      fi
      cmp /tmp/ref /tmp/trial
    done
  done
  printf '.quit\n' >&"$input"
  wait "$pid"
}
if [[ ${1:-} == cache* ]]; then
  if [[ $1 == cache-claims ]]; then
    for layout in balanced skew; do
      pair "claims-$layout" quantity lt 25 cents + "sf10/$layout/"*.parquet
      pair "claims-$layout-group" discount ge 3 cents '+#' "sf10/$layout/"*.parquet
    done
    exit 0
  fi
  if [[ $1 == cache-prejoin* ]]; then
    pair serialtaxi PULocationID lt 100 passenger_count '#' yellow/*.parquet
    pair serialeq PULocationID eq 132 passenger_count '#' yellow/*.parquet
    pair taxi PULocationID lt 100 passenger_count '+#' yellow/*.parquet
    pair sparse PULocationID eq 132 passenger_count '+#' yellow/*.parquet
    pair dense PUlocationID ge 10 DOlocationID '+#' fhv/*.parquet
    pair hits RegionID lt 100 ResolutionWidth '+#' hits/[0-7].parquet
    pair click RegionID lt 100 ResolutionWidth '+#' hits/*.parquet
    pair scan PULocationID lt 100 passenger_count + yellow/*.parquet
    for sf in sf1 sf10; do
      for layout in balanced skew; do
        pair "$sf-$layout" quantity lt 25 cents + "$sf/$layout/"*.parquet
        pair "$sf-$layout-group" discount ge 3 cents '+#' "$sf/$layout/"*.parquet
      done
    done
    exit 0
  fi
  if [[ $1 == cache-lookup* ]]; then
    pair taxiserial PULocationID lt 100 passenger_count yellow/*.parquet
    pair zoneeq PULocationID eq 132 passenger_count + yellow/*.parquet
    pair hitsscan RegionID lt 100 ResolutionWidth + hits/[0-7].parquet
    pair width ResolutionWidth ge 1440 RegionID + hits/[0-7].parquet
    pair click RegionID lt 100 ResolutionWidth + hits/*.parquet
  fi
  pair taxi PULocationID lt 100 passenger_count + yellow/*.parquet
  pair taxigroup PULocationID lt 100 passenger_count '+#' yellow/*.parquet
  pair hits RegionID lt 100 ResolutionWidth '+#' hits/[0-7].parquet
  pair sparse PULocationID eq 132 passenger_count '+#' yellow/*.parquet
  pair dense PUlocationID ge 10 DOlocationID '+#' fhv/*.parquet
  pair one PULocationID lt 100 cents + yellow_one.parquet
  if [[ $1 != cache-affinity ]]; then
    pair serialgroup PULocationID lt 100 passenger_count '#' yellow/*.parquet
    pair serialscan RegionID lt 100 ResolutionWidth hits/[0-7].parquet
  fi
  if [[ $1 == cache-final ]]; then
    pair null PUlocationID nu 0 DOlocationID + fhv/*.parquet
    pair click RegionID lt 100 ResolutionWidth + hits/*.parquet
    pair clickgroup RegionID lt 100 ResolutionWidth '+#' hits/*.parquet
  fi
  exit 0
fi
if [[ ${1:-} == smoke ]]; then
  pair smoke RegionID lt 100 ResolutionWidth '+#' hits/0.parquet
  exit
fi
pair time pickup_datetime ge 1719792000000000 DOlocationID + fhv/*.parquet
pair fhv PUlocationID lt 100 DOlocationID + fhv/*.parquet
pair null PUlocationID nu 0 DOlocationID + fhv/*.parquet
pair taxi PULocationID lt 100 passenger_count + yellow/*.parquet
pair taxigroup PULocationID lt 100 passenger_count '+#' yellow/*.parquet
pair hits RegionID lt 100 ResolutionWidth '+#' hits/[0-7].parquet
pair sparse PULocationID eq 132 passenger_count '+#' yellow/*.parquet
pair dense PUlocationID ge 10 DOlocationID '+#' fhv/*.parquet
pair uneven PULocationID ge 200 passenger_count + yellow/0[1-5].parquet
pair one PULocationID lt 100 cents + yellow_one.parquet
pair serialgroup PULocationID lt 100 passenger_count '#' yellow/*.parquet
pair serialtime pickup_datetime ge 1719792000000000 DOlocationID fhv/*.parquet
# Cluster the two largest inputs at the beginning. All 41M trips appear once.
pair skew PULocationID lt 100 cents + skew/part={0..13}/*.parquet
pair fhvgroup PUlocationID lt 100 DOlocationID '+#' fhv/*.parquet
pair different ResolutionWidth ge 1440 RegionID + hits/[0-7].parquet
if [[ ${1:-} == full ]]; then
  pair click RegionID lt 100 ResolutionWidth + hits/*.parquet
  pair clickgroup RegionID lt 100 ResolutionWidth '+#' hits/*.parquet
fi
