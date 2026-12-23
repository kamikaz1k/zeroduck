#!/bin/bash
# Both services must be running. Apple is persistent, Docker is temporary.
set -euo pipefail
cd "$(dirname "$0")/../.."
out=$(mktemp -d .build/vm-comparison.XXXXXX)
echo "Saving results to $out"
g=benchmarks/vm/guests.sh
test -s .build/vm-input/files.sha256
test -s .build/vm-input/clang.tar
test -s .build/vm-input/gcc.tar
(cd .build/vm-input/snappy && shasum -a 256 -c ../../../benchmarks/results/vm/snappy.sha256)
.venv/bin/python benchmarks/vm/page_index.py
cp .build/vm-input/pages.sha256 "$out/"
"$g" docker
trap 'docker stop -t 2 zpar-diagnostic >/dev/null || true' EXIT
"$g" control bash /scripts/vm/stage.sh control >"$out/docker-stage.log"
for rt in apple control; do
  "$g" "$rt" bash -ec '
    gcc -O2 -Wall -Wextra /scripts/vm/pages.c -o /tmp/pages
    if [[ $1 == control ]]; then cd /tmp/parquet; fi
    sha256sum table duckdb
    ./duckdb --version
  ' _ "$rt" >"$out/$rt-bins.log"
done
cmp "$out/apple-bins.log" "$out/control-bins.log"
"$g" apple bash -ec 'cmp manifest /inputs/files.sha256 && sha256sum --quiet -c manifest'
for study in timings ablate diagnose; do bash "benchmarks/vm/$study.sh" "$out"; done
for rt in apple control; do
  "$g" "$rt" bash /scripts/vm/stream.sh >"$out/$rt-stream.csv" 2>"$out/$rt-stream.log"
done
for study in libc cores; do bash "benchmarks/vm/$study.sh" "$out"; done
for rt in apple control; do
  for name in url raw; do
    "$g" "$rt" bash /scripts/vm/profile.sh "$rt" "$name" 1 >"$out/$rt-$name.prof" 2>"$out/$rt-$name.err"
  done
  "$g" "$rt" bash /scripts/vm/codec.sh "$rt" >"$out/$rt-replay.csv" 2>"$out/$rt-replay.log"
done
bash benchmarks/vm/originals.sh "$out"
.venv/bin/python benchmarks/vm/report.py "$out" >"$out/tables.md"
