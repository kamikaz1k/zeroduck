#!/bin/bash
set -euo pipefail
f=$(mktemp /tmp/zd-meter.XXXXXXXX)
cc -std=c11 -O2 -Wall -Wextra -Werror /scripts/stream/meter.c -o "$f"
mv "$f" /tmp/zd-remote-meter
/store/parquet/duckdb -version
