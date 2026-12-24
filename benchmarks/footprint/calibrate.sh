#!/bin/bash
set -euo pipefail
tmp=$1
export LD_LIBRARY_PATH=$tmp/usr/lib/aarch64-linux-gnu
gcc -O2 -no-pie -Wall -Werror -pthread /scripts/footprint/calibrate.c -o "$tmp/calibrate"
pc=$(nm "$tmp/calibrate" | awk '$3=="counted_loop"{print "0x"$1}')
[[ $pc =~ ^0x[[:xdigit:]]+$ ]]
for mode in full window; do
  file=$tmp/$mode.test
  "$tmp/usr/bin/qemu-aarch64" -cpu neoverse-n1 \
    -plugin "$tmp/count.so,first=$pc,last=$((pc+12)),out=$file,mode=$mode" \
    "$tmp/calibrate" "$mode" >/dev/null
  result=$(awk -F, '$1=="pc" {print $3}' "$file" | xargs)
  if [[ $mode == full ]]; then want='36016 36016 10'
  else want='36000 36000 8'; fi
  [[ $result == "$want" && $(grep -c '^worker,' "$file") == 9 ]]
  echo "$mode $result"
done
