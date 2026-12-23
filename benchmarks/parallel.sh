#!/bin/bash
set -euo pipefail
export HOME=/tmp LC_ALL=C
cd /tmp
db=/bench/duckdb
bin=/bench/parallel
$db -version >&2
sha256sum "$bin" /bench/query "$db" >&2
echo rows,codec,shards,engine,round,start,end,matches,sum,defined
codecs=(uncompressed snappy); shards=(1 8 64)
if [[ ${1:-} == codecs ]]; then codecs=(zstd uncompressed snappy); shards=(8); fi
for n in 100000000; do
  reference=''
  for codec in "${codecs[@]}"; do
    for k in "${shards[@]}"; do
      mkdir data
      {
        echo 'SET threads=1;'
        for ((j=0;j<k;j++)); do
          echo "COPY (SELECT if(hash(i,53)%5=0,NULL,(i*73)%2000003-1000000)::BIGINT revenue,
          i::BIGINT unused, if(hash(i,17)%10=0,NULL,(i*7919)%1000003-499000)::INTEGER buyer
          FROM range($((j*n/k)),$(((j+1)*n/k))) t(i)) TO 'data/$j.parquet'
          (FORMAT PARQUET, ROW_GROUP_SIZE 122880, COMPRESSION $codec);"
        done
      } | "$db" -batch
      sql="SELECT count(*),sum(revenue),count(revenue) FROM read_parquet('data/*.parquet') WHERE buyer>=1000"
      answer=$("$db" -csv -noheader -c "$sql")
      [[ -z $reference || $answer == "$reference" ]]
      reference=$answer
      echo "layout $n $codec $k $(du -sk data | cut -f1) KiB" >&2
      "$bin" buyer ge 1000 revenue data/*.parquet >result &
      pid=$!
      peak=0 anon=0 mapped=0
      while [[ -r /proc/$pid/status ]]; do
        while read -r key value rest; do
          case $key in
          VmHWM:) if ((value>peak)); then peak=$value; fi ;;
          RssAnon:) if ((value>anon)); then anon=$value; fi ;;
          RssFile:) if ((value>mapped)); then mapped=$value; fi ;;
          esac
        done 2>/dev/null <"/proc/$pid/status" || :
        sleep .002
      done
      wait "$pid"
      [[ $(cat result) == "$answer" ]]
      echo "memory $n $codec $k $peak $anon $mapped" >&2
      if [[ ${1:-} == codecs ]]; then
        "$bin" buyer ge 1000 revenue + data/*.parquet >result &
        pid=$!
        totalpeak=0
        while [[ -r /proc/$pid/status ]]; do
          children=$(cat "/proc/$pid/task/$pid/children" 2>/dev/null || :)
          sum=0
          for p in $pid $children; do
            while read -r key value rest; do
              if [[ $key == VmRSS: ]]; then sum=$((sum+value)); break; fi
            done 2>/dev/null <"/proc/$p/status" || :
          done
          if ((sum>totalpeak)); then totalpeak=$sum; fi
          sleep .002
        done
        wait "$pid"
        [[ $(cat result) == "$answer" ]]
        echo "treeRSS_KiB $n $codec $k $totalpeak" >&2
      fi
      # Advisory Linux file-cache eviction in the disposable volume.
      for engine in table parallel duck1 duck8; do
        sync
        for file in data/*.parquet; do dd if="$file" iflag=nocache count=0 status=none; done
        start=$EPOCHREALTIME
        case "$engine" in
          table) "$bin" buyer ge 1000 revenue data/*.parquet >result ;;
          parallel) "$bin" buyer ge 1000 revenue + data/*.parquet >result ;;
          duck*) "$db" -csv -noheader -c "SET threads=${engine#duck}; $sql" >result ;;
        esac
        end=$EPOCHREALTIME
        [[ $(cat result) == "$answer" ]]
        echo "$n,$codec,$k,$engine,cold,$start,$end,$answer"
      done
      for r in {0..4}; do
        engines=(table parallel)
        if ((r%2)); then engines=(parallel table); fi
        for engine in "${engines[@]}"; do
          start=$EPOCHREALTIME
          if [[ $engine == table ]]; then
            "$bin" buyer ge 1000 revenue data/*.parquet >result
          else
            "$bin" buyer ge 1000 revenue + data/*.parquet >result
          fi
          end=$EPOCHREALTIME
          [[ $(cat result) == "$answer" ]]
          echo "$n,$codec,$k,$engine,$r,$start,$end,$answer"
        done
      done
      for threads in 1 8 default; do
        echo "resident $n $codec $k $threads" >&2
        {
          if [[ $threads != default ]]; then echo "SET threads=$threads;"; fi
          echo "SELECT current_setting('threads');"
          echo '.timer on'
          for r in {0..4}; do echo "$sql;"; done
        } | "$db" -batch -csv -noheader >resident 2>&1
        cat resident >&2
        [[ $(grep -Fxc "$answer" resident) == 5 ]]
      done
      # Only generated fixtures in the disposable Docker volume.
      for ((j=0;j<k;j++)); do unlink "data/$j.parquet"; done
      rmdir data
    done
  done
done
