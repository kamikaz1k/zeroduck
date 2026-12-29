#!/bin/bash
# In the Apple guest, local scratch only. Keep the persistent benchmark volume intact.
set -euo pipefail
mkdir -p /tmp/ml32
cd /tmp/ml32
cp /binset/sql-compact zero
cp /inputs/ml32/{bound,build,probe,groups,grouped,capped,paged,cut,pbuild,fold,one,cut-one} .
cp /inputs/ml32/segments extract
cp /inputs/ml32/{dev,hold}.{tsv,answers} /inputs/ml32/inputs.sha256 .
for layout in u1 u32 m32 u128; do
  if [[ ! -d $layout ]]; then cp -r "/inputs/ml32/$layout" .; fi
done
sha256sum --quiet -c inputs.sha256
test "$(sha256sum zero|cut -d' ' -f1)" = 16aedd848f3efb77f071e56a34ada2ffb1bb60ad0cce89edafd17b5c09897a63
test "$(sha256sum /store/parquet/duckdb|cut -d' ' -f1)" = d889f0b27a8f601ec6a83b76806509de8269c0d9f07966cd6d9460ef07a07627
sha256sum zero /store/parquet/duckdb dev.tsv hold.tsv dev.answers hold.answers
