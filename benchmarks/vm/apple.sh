#!/bin/bash
# Run the existing guest-local binaries against the staged data. No rebuild.
set -euo pipefail
cd "$(dirname "$0")/../.."
g=benchmarks/vm/guests.sh
out=$(mktemp -d .build/apple-vm.XXXXXX)
echo "Results in $out" >&2
"$g" apple bash -ec '
  test "$PWD" = /store/parquet
  test "$(nproc)" = 8
  gcc -O2 -Wall -Wextra /scripts/vm/pages.c -o /tmp/pages
  sha256sum table duckdb
  ./duckdb --version
  df -hT .
' >"$out/environment.log"
"$g" apple env CASES="${CASES:-original37:8 original38:8}" ROUNDS="${ROUNDS:-7}" \
  bash /scripts/vm/query.sh apple original 1 >"$out/times.csv" 2>"$out/checks.log"
.venv/bin/python - "$out/times.csv" <<'PY'
import collections, csv, statistics, sys
groups=collections.defaultdict(list)
with open(sys.argv[1]) as f:
    for row in csv.DictReader(f):
        if int(row['round']):
            groups[row['case'],row['threads'],row['engine']].append(int(row['us'])/1000)
for key,vals in sorted(groups.items()):
    print(*key, f'{statistics.median(vals):.2f} ms (n={len(vals)})')
PY
