#!/bin/bash
# Literal SQL overlay. The previous reader remains independently buildable.
set -euo pipefail
cd "$(dirname "$0")"
export LC_ALL=C
(( $# == 0 ))
{
  bash ../adaptive/source.sh
  cat order.hex runs.hex merge.hex finish.hex input.hex labels.hex scan.hex start.hex fixed.hex radix.hex tree.hex
} | awk -v expected=21264 -f ../adaptive/select.awk - hooks.hex
