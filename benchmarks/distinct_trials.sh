#!/bin/bash
# Run inside the same isolated container as join_trials.sh.
set -euo pipefail
case $1 in
  columnsSkew|columnsPhrases) export COMPARE_READER=v19 CLICK_READER=table ;;
  columnsDistinct|columnsDistinctGroups|columnsDistinct100) export COMPARE_READER=flat-set CLICK_READER=banks ;;
  columnsMembership|columnsStress) export COMPARE_READER=v21 CLICK_READER=table ;;
  *) exit 2 ;;
esac
if [[ ${2:-} == four && $1 == columnsDistinct* ]]; then
  export COMPARE_READER=v22 CLICK_READER=four
fi
bash /scripts/join_trials.sh time "$1"
