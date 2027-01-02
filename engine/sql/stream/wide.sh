#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export LC_ALL=C
{
  bash source.sh
  cat ../native/list-core.hex list-links.hex
} | awk -v expected=15216 -f ../adaptive/select.awk - wide.hex ../native/arena.hex
