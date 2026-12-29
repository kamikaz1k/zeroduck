#!/bin/bash
# Run inside the offline guest on the same CPU set for all participants.
set -euo pipefail
cd /tmp/ml32
export LC_ALL=C
if [[ $1 == prepare ]];then
  cp -r /inputs/ml32/stream .
  cp /inputs/ml32/keys keybuild
  cp /inputs/ml32/{delta,fold,ingest} .
  chmod +x delta fold ingest keybuild
  mkdir -p stream-cache
  gcc -std=c11 -O2 -Wall -Wextra -Werror -pthread /scripts/movielens/stream.c -o streaming
  sha256sum --quiet -c stream/check
  sha256sum --quiet -c stream/columns.sha256
  cat stream/manifest stream/requests | sha256sum | grep -qF "$(cat stream/canary.sha256)"
  taskset -c 0-3 ./streaming prepare 0 1 | sha256sum --quiet -c stream/segments.sha256
  taskset -c 0-3 ./streaming preflight 0 1 | sha256sum --quiet -c stream/segments.sha256
  taskset -c 0-3 ./streaming combine-check 0 1 | sha256sum --quiet -c stream/segments.sha256
  cat stream-cache/???.keys | sha256sum --quiet -c stream/segments.sha256
  sha256sum zero /store/parquet/duckdb keybuild delta fold ingest streaming stream/manifest stream/requests stream/check stream/columns >stream-pinned
  cat stream-pinned
  exit 0
fi
sha256sum --quiet -c stream-pinned
sha256sum --quiet -c stream/check
cat stream-cache/???.keys | sha256sum --quiet -c stream/segments.sha256
cat stream-pinned >&2
exec taskset -c 0-3 ./streaming "$@"
