#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
g=benchmarks/vm/guests.sh
out=$1
for rt in apple control; do
  "$g" "$rt" bash -ec 'gcc -O2 -Wall -Wextra -Werror -pthread -fno-builtin-memcpy -march=armv8.1-a /scripts/vm/osbench.c -o /tmp/osbench; sha256sum /tmp/osbench /tmp/pages' >"$out/$rt-probes.log"
done
cmp "$out/apple-probes.log" "$out/control-probes.log"
for rt in control apple; do
  dir=/tmp/parquet
  if [[ $rt == apple ]]; then dir=/store/parquet; fi
  for test in cpu memory local host; do
    echo "$rt $test"
    case $test in
      cpu|memory) args=("$test") ;;
      local) args=(io "$dir/decode/URL-NONE-0.parquet") ;;
      host) args=(io /host/decode/URL-NONE-0.parquet) ;;
    esac
    "$g" "$rt" /tmp/osbench "${args[@]}" >"$out/$rt-$test.csv"
  done
done
"$g" control /tmp/pages small /tmp/osbench memory >"$out/control-4k.csv"
