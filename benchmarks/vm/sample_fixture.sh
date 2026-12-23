#!/bin/bash
# Exercise real readers, CLI, clock and result comparisons on synthetic inputs.
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cd "$tmp"
ln -s /inputs/sample-fixtures/hits hits
cp /binset/duckdb ./duckdb
bash -n /scripts/vm/sample_lists.sh
bash -n /scripts/vm/sample_cases.sh
bash /scripts/vm/sample_lists.sh control-copy 12 a "$1" \
  check-{os,agent,language,source,visitors,country,minor,pages,original,titles,campaign,ip,referer,prefix}
