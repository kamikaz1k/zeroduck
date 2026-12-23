#!/bin/bash
# Real reader processes on the generated data, outside benchmark results.
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cd "$tmp"
ln -s /inputs/sample-fixtures/hits hits
cp /binset/duckdb ./duckdb
cases=(check-{os,agent,language,source,visitors,country,minor,pages,original,titles,campaign,ip,referer,prefix})
if [[ $2 == b ]]; then
  reverse=()
  for ((p=${#cases[@]}-1;p>=0;p--)); do reverse+=("${cases[p]}"); done
  cases=("${reverse[@]}")
fi
bash -n /scripts/vm/connected.sh
bash /scripts/vm/connected.sh channel-next "$2" 12 --sample "$1" control-copy "${cases[@]}"
