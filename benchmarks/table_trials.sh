#!/bin/bash
set -euo pipefail
export HOME=/tmp LC_ALL=C
cd /tmp
db=/bench/duckdb
bin=/bench/measured
$db -version >&2
sha256sum "$bin" /bench/query "$db" >&2
echo rows,codec,shards,engine,round,start,end,matches,sum,defined
for n in 10000000 100000000; do
  reference=''
  for codec in uncompressed snappy; do
    for k in 1 8 64; do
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
      for r in {0..6}; do
        engines=(table)
        if ((k==1)); then
          engines+=(query)
          if ((r%2)); then engines=(query table); fi
        fi
        for engine in "${engines[@]}"; do
          start=$EPOCHREALTIME
          if [[ $engine == table ]]; then
            "$bin" buyer ge 1000 revenue data/*.parquet >result
          else
            /bench/query buyer ge 1000 revenue <data/0.parquet >result
          fi
          end=$EPOCHREALTIME
          [[ $(cat result) == "$answer" ]]
          echo "$n,$codec,$k,$engine,$r,$start,$end,$answer"
        done
      done
      for threads in 1 default; do
        echo "resident $n $codec $k $threads" >&2
        {
          if [[ $threads == 1 ]]; then echo 'SET threads=1;'; fi
          echo "SELECT current_setting('threads');"
          echo '.timer on'
          for r in {0..6}; do echo "$sql;"; done
        } | "$db" -batch -csv -noheader >resident 2>&1
        cat resident >&2
        [[ $(grep -Fxc "$answer" resident) == 7 ]]
      done
      # Only generated fixtures in the disposable Docker volume.
      for ((j=0;j<k;j++)); do unlink "data/$j.parquet"; done
      rmdir data
    done
  done
done
