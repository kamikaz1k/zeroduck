#!/bin/bash
# Linux/AArch64 research entry point. CWD contains the packed executables.
# Admit and pin the immutable files once for a stream of SQL statements.
set -euo pipefail
source "$(dirname "$0")/snapshot.sh"
source "$(dirname "$0")/fine.sh"
if (( $# < 4 ));then
  echo "usage: bash catalog.sh {refresh|query} FILES.sha256 STATE COLUMN [SQL]" >&2
  exit 2
fi
mode=$1 manifest=$2 state=$3 column=$4
[[ $column =~ ^[a-zA-Z_][a-zA-Z_0-9]*$ ]] || exit 2
kind=${INDEX_KIND:-files}
case "$kind" in
  files)  reader=./bound;  slot=$column ;;
  groups) reader=./capped; slot=$column@groups ;;
  pages)  reader=./paged;  slot=$column@pages ;;
  *) exit 2 ;;
esac
inspect_snapshot "$manifest"
case "$mode" in
  refresh)
    (( $# == 4 )) || exit 2
    if [[ $kind == files ]];then FORMAT=binary refresh "$state" "$column"
    else refresh_fine "$state" "$column" "$kind" "$manifest.spans";fi
    ;;
  query)
    (( $# <= 5 )) || exit 2
    pin "$state" "$slot"
    location=$(locator "$column")
    if [[ -z $location ]];then echo 'No exact snapshot match. Scanning all live files.' >&2;fi
    if (( $# == 5 ));then
      exec "$reader" --sql "$5" "$location" '' "${live[@]}"
    fi
    while IFS= read -r sql || [[ -n $sql ]];do
      [[ -n $sql ]] || continue
      "$reader" --sql "$sql" "$location" '' "${live[@]}" </dev/null
    done
    ;;
  *) exit 2 ;;
esac
