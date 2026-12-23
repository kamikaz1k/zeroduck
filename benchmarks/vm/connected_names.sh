#!/bin/bash
# Exercise the exact setup function for the two colliding query labels.
set -euo pipefail
export LC_ALL=C ORIGINAL=$PWD/hits
source /scripts/vm/scan_cases.sh
source /scripts/vm/alternate_cases.sh
source /scripts/vm/sample_cases.sh
sample=
source <(sed -n '/^connected_setup() {/,/^}/p' /scripts/vm/connected.sh)
# With the old unscoped call, these two IDs were no longer unique.
key=original37
scan_setup "$key"
[[ $key == URL ]]
key=original38
scan_setup "$key"
[[ $key == Title ]]
count=0
for label in "$@"; do
  key=$label
  connected_setup "$key"
  [[ $key == "$label" && -n $sql && ${#args[@]} -gt 0 ]]
  case $key in
    original37) [[ ${args[1]} == URL && $sql == *'CounterID=62'* ]] ;;
    original38) [[ ${args[1]} == Title && $sql == *'CounterID=62'* ]] ;;
    URL|Title) [[ ${args[0]} == "$label" && $sql != *'CounterID=62'* ]] ;;
  esac
  for sample in adjacent spaced; do
    if [[ $label == check-* ]]; then
      sample_files "$sample"
      connected_setup "$label"
      [[ $key == "$label" && -n $sql && ${#args[@]} -gt 0 ]]
    fi
  done
  sample=
  ((++count))
done
[[ $count == 32 ]]
echo 'Reproduced Q37 and Q38 collisions. All 32 fixed labels and both alternative file lists now stay distinct.'
