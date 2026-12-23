#!/bin/bash
set -euo pipefail
if [[ $1 == apple ]]; then root=/store/parquet; else root=/tmp/parquet; fi
for bundle in gcc clang; do
  mkdir -p /tmp/"$bundle"
  cd /tmp/"$bundle"
  tar xf /inputs/"$bundle".tar
  for f in *.deb; do dpkg-deb -x "$f" .; done
done
cd /tmp/clang
export LD_LIBRARY_PATH=$PWD/usr/lib/aarch64-linux-gnu
cc=(./usr/bin/clang++-14 -isystem /tmp/gcc/usr/include/c++/12 -isystem /tmp/gcc/usr/include/aarch64-linux-gnu/c++/12 -fno-addrsig -O3 -DNDEBUG -std=c++17 -I/inputs/snappy)
"${cc[@]}" -S /inputs/snappy/snappy.cc -o stock.s
awk -f /scripts/vm/split.awk stock.s >split.s
"${cc[@]}" -c /scripts/vm/codec.cpp /inputs/snappy/snappy-{sinksource,stubs-internal}.cc
for v in stock split; do
  gcc "$v.s" codec.o snappy-*.o -l:libstdc++.so.6 -lm -o "$v"
  sha256sum "$v.s" "$v" >&2
done
cd "$root"
echo shape,build,block,round,pages,bytes,ns
for shape in URL Title many spread; do
  block=0
  for v in stock split split stock; do
    block=$((block+1))
    digest=$(/tmp/clang/"$v" "$shape" "$v" "$block" 2>&3 | sha256sum | cut -d' ' -f1)
    grep -Fx "$digest $shape" /inputs/pages.sha256 >&2
  done
done 3>&1
