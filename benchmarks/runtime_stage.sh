#!/bin/bash
# Populate both locations inside an otherwise disposable Linux guest.
set -euo pipefail
export LC_ALL=C HOME=/tmp
cd /tmp
mkdir -p local host
ln -sfn /data/decode host/decode
ln -sfn /data/taxi host/taxi
ln -sfn /binset/projected host/projected
cp /binset/{duckdb,table} .
sha256sum duckdb table
./duckdb --version
uname -srmo
id
taskset -pc $$
[[ $(nproc) == 8 ]]
df -hT /tmp /data/hits
grep -E 'MemTotal|SwapTotal' /proc/meminfo
test "$(stat -f -c %T /tmp)" = ext2/ext3
cd host
[[ $(ls projected/*.parquet | wc -l) == 100 ]]
sha256sum taxi/*.parquet decode/{URL-NONE,URL-SNAPPY,Title-SNAPPY}-*.parquet >/tmp/checks
sha256sum /tmp/checks
mkdir -p ../local/decode
needed=$(du -skL projected taxi decode | awk '{n+=$1}END{print n}')
space=$(df -Pk /tmp | awk 'NR==2{print $4}')
((space > needed + 3145728))
start=$EPOCHREALTIME
cp -RL projected taxi ../local/
cp decode/{URL-NONE,URL-SNAPPY,Title-SNAPPY}-*.parquet ../local/decode/
sync -f ../local
end=$EPOCHREALTIME
echo copy_us=$((10#${end/./}-10#${start/./}))
cd ../local
sha256sum -c --quiet /tmp/checks
sha256sum -c --quiet /scripts/results/runtimes/projected.sha256
echo "All 124 staged files verified"
