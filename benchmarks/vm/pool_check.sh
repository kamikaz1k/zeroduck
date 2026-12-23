#!/bin/bash
# A persistent reader must overwrite its working bytes even if all are nonzero.
set -euo pipefail
export LC_ALL=C HOME=/tmp ORIGINAL=$PWD/hits
source /scripts/vm/alternate_cases.sh
source /scripts/vm/channel_client.sh
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
readers=(channel-{hard,reset,brief,pool,nomap,partial,poolnowipe,poolnohide,limited,dirty})
for exe in "${readers[@]}" channel-hitpool channel-badpool; do
  cp "/binset/$exe" "$tmp"
done
sha256sum "$tmp"/channel-* ./duckdb >&2
mkfifo "$tmp/request"
for key in check-original check-titles check-ip check-prefix check-referer check-campaign; do
  alternate_setup "$key"
  channel_frame "${args[@]}" >"$tmp/$key.frame"
  ./duckdb -batch -bail -csv -noheader -c "SET threads=8; $sql" >"$tmp/$key"
  [[ $(wc -l <"$tmp/$key") == 1 ]]
  echo "$key $(sha256sum <"$tmp/$key")" >&2
  if [[ $key == check-prefix || $key == check-referer ]]; then
    args[4]=@
    channel_frame "${args[@]}" >"$tmp/$key-serial.frame"
  fi
done

# Trace both success on checkout and a failed cleanup before a second request.
cat "$tmp/check-original.frame" "$tmp/check-prefix.frame" >"$tmp/negative"
for exe in channel-hitpool channel-badpool; do
  result=0
  timeout 30 "$tmp/$exe" <"$tmp/negative" >"$tmp/out" || result=$?
  [[ $result == 2 ]] || { echo "$exe exited $result" >&2; exit 1; }
  if [[ $exe == channel-hitpool ]]; then
    [[ ! -s $tmp/out ]]
  else
    cmp "$tmp/out" "$tmp/check-original" >&2
  fi
  echo "$exe stopped with no acknowledgement" >&2
done

# The actual mapping cannot fit under this address-space limit.
# A serial scan needs one ordinary scratch mapping at a time.
cat "$tmp/check-prefix-serial.frame" "$tmp/check-referer-serial.frame" >"$tmp/limited"
{ cat "$tmp/check-prefix"; printf '.\n'; cat "$tmp/check-referer"; printf '.\n'; } >"$tmp/expected"
(ulimit -v 4194304; exec timeout 45 "$tmp/channel-pool" <"$tmp/limited") >"$tmp/out"
cmp "$tmp/out" "$tmp/expected" >&2
echo "two replies under a 4 GiB address-space limit" >&2

pool_counts() {
  local -a fields
  read -ra fields <"/proc/$pid/stat"
  [[ ${fields[0]} == "$pid" && ${#fields[@]} -gt 18 ]]
  minor=${fields[10]}
  major=${fields[12]}
}
echo 'reader,key,trial,minor,major,rss_kib,vsz_kib'
for exe in "${readers[@]}"; do
  exec {receive}< <(exec "$tmp/$exe" <"$tmp/request")
  pid=$!
  exec {send}>"$tmp/request"
  i=0 max=0 cap=0
  case $exe in
    channel-limited) cap=12 ;;
    channel-brief) cap=24 ;;
    channel-pool|channel-dirty) cap=96 ;;
  esac
  for ((r=1;r<=${REPEATS:-3};r++)); do
    for key in check-original check-original check-ip check-referer-serial check-referer \
               check-prefix check-campaign check-titles check-titles check-prefix-serial; do
      pool_counts
      m=$minor b=$major
      cat "$tmp/$key.frame" >&"$send"
      channel_result >"$tmp/out"
      cmp "$tmp/${key%-serial}" "$tmp/out" >&2
      pool_counts
      ((minor>=m && major>=b))
      if ((i==0));then
        cat "/proc/$pid/maps" >"$tmp/maps"
        if grep -qF '.parquet' "$tmp/maps";then exit 1;fi
      fi
      cmp "$tmp/maps" "/proc/$pid/maps" >&2
      read -r resident virtual < <(awk '
        $1=="Size:" {size+=$2}
        $1=="Rss:" {rss+=$2}
        END{if(!rss||!size) exit 1; print rss,size}
      ' "/proc/$pid/smaps")
      echo "$exe,$key,$r,$((minor-m)),$((major-b)),$resident,$virtual"
      if [[ $exe == channel-hard ]]; then baseline=$virtual; fi
      if [[ $exe == channel-hard || $exe == channel-nomap || $exe == channel-partial || $exe == channel-poolno* ]]; then
        extra=0
      else
        extra=$((8*656*1024))
      fi
      ((virtual>=baseline+extra-64 && virtual<=baseline+extra+64))
      ((resident<=(cap+2)*1024))
      if ((resident>max));then max=$resident;fi
      ((++i))
    done
  done
  exec {send}>&-
  wait "$pid"
  exec {receive}<&-
  if [[ $exe == channel-dirty ]]; then ((max>=96*1024));fi
  if ((cap));then ((max>2048));fi
  echo "$exe $i requests, peak idle RSS $max KiB, cap $cap MiB" >&2
done
