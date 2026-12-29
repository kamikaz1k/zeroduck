#!/bin/bash
# Host. See README for staging, before running this gate.
set -euo pipefail
cd "$(dirname "$0")/../.."
bash tests/sql/layout.sh >.build/ml32/reader-layout.log
bash benchmarks/movielens/pack.sh >.build/ml32/pack.log
bash benchmarks/movielens/trace-pack.sh >>.build/ml32/pack.log
.venv/bin/python benchmarks/movielens/layout.py
.venv/bin/python benchmarks/movielens/bind_test.py
.venv/bin/python benchmarks/movielens/prove.py
bash benchmarks/vm/guests.sh apple bash /scripts/movielens/check.sh >.build/ml32/check.log
bash benchmarks/vm/guests.sh apple bash /scripts/movielens/delta-check.sh
bash benchmarks/vm/guests.sh apple bash /scripts/movielens/group-test.sh |tee .build/ml32/group-test.log
bash benchmarks/vm/guests.sh apple bash /scripts/movielens/page-test.sh |tee .build/ml32/page-test.log
bash benchmarks/vm/guests.sh apple env ONE_WRITER=1 bash /scripts/movielens/page-test.sh |tee .build/ml32/page-one.log
bash benchmarks/vm/guests.sh apple bash /scripts/movielens/catalog-test.sh
for reader in bound grouped groups capped paged;do
  echo "SQL regression · $reader"
  .venv/bin/python tests/sql/check_queries.py --apple --reader ".build/vm-input/ml32/$reader"
done
results=${ML_RESULTS:-benchmarks/results/movielens}
cp .build/ml32/check.log .build/ml32/group-oracle.json "$results/"
for k in ingest delta;do cp ".build/ml32/$k-oracle.json" "$results/$k-verified.json";done
cp .build/vm-input/ml32/audit/expected.json "$results/verified.json"
