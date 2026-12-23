#!/bin/bash
# Control what happens between two requests to revisit the same set of records.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/alternate_cases.sh
source /scripts/vm/channel_client.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
readers=(channel-{hard,keys,advice,idle,denied,unavailable})
for exe in "${readers[@]}"; do cp "/binset/$exe" "$tmp/"; done
sha256sum "$tmp"/channel-* ./duckdb >&2
mkfifo "$tmp/request"
for key in check-original check-titles check-ip check-prefix check-referer; do
  alternate_setup "$key"
  channel_frame "${args[@]}" >"$tmp/$key.frame"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/$key"
  [[ $(wc -l <"$tmp/$key") == 1 ]]
  echo "$key $(sha256sum <"$tmp/$key")" >&2
  if [[ $key == check-prefix || $key == check-referer ]]; then
    [[ ${args[4]} == +@ && ${#args[@]} == 13 ]]
    args[4]=@
    channel_frame "${args[@]}" >"$tmp/$key-serial.frame"
  fi
done
idle_call() {
  cat "$tmp/$1.frame" >&"$send"
  channel_result >"$tmp/out"
  cmp "$tmp/${1%-serial}" "$tmp/out" >&2 || {
    echo "bad response $exe $1" >&2
    exit 1
  }
}
idle_counts() {
  local -a fields
  read -ra fields <"/proc/$pid/stat"
  [[ ${fields[0]} == "$pid" && ${#fields[@]} -gt 18 ]]
  minor=${fields[10]}
  major=${fields[12]}
  user=${fields[15]}
  kernel=${fields[16]}
}
echo 'reader,key,trial,intervening,minor,major,user_ticks,kernel_ticks,rss_kib,excluded_kib,hz'
hz=$(getconf CLK_TCK)
for exe in "${readers[@]}"; do
  exec {receive}< <(exec "$tmp/$exe" <"$tmp/request")
  pid=$!
  exec {send}>"$tmp/request"
  for k in check-original check-titles; do
    idle_call "$k"
    for ((r=1;r<=${REPEATS:-3};r++)); do
      sequence=(none check-ip check-prefix-serial check-prefix check-referer-serial check-referer)
      if ((r%2==0));then
        sequence=(check-referer check-referer-serial check-prefix check-prefix-serial check-ip none)
      fi
      for intervening in "${sequence[@]}"; do
        if [[ $intervening != none ]]; then idle_call "$intervening"; fi
        idle_counts
        m=$minor b=$major u=$user s=$kernel
        idle_call "$k"
        idle_counts
        ((minor>=m && major>=b && user>=u && kernel>=s))
        read -r resident excluded < <(awk '
          $1=="Size:" {area=$2}
          $1=="Rss:" {rss+=$2}
          $1=="VmFlags:" {for(i=2;i<=NF;i++) if($i=="dc") excluded+=area}
          END{if(!rss)exit 1; print rss,excluded+0}
        ' "/proc/$pid/smaps")
        if [[ $exe == channel-idle ]]; then
          [[ $excluded == 1314816 ]]
        else
          [[ $excluded == 0 ]]
        fi
        if [[ $exe == channel-denied || $exe == channel-hard ]]; then
          ((resident<8192))
        else
          ((resident>131072))
        fi
        echo "$exe,$k,$r,$intervening,$((minor-m)),$((major-b)),$((user-u)),$((kernel-s)),$resident,$excluded,$hz"
      done
    done
  done
  exec {send}>&-
  wait "$pid"
  exec {receive}<&-
done
