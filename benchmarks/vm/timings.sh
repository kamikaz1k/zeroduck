#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
g=benchmarks/vm/guests.sh
out=$1
mkdir -p "$out"
trial() {
  local guest=$1 treatment=$2 block=$3
  shift 3
  local tag=$guest-$treatment-$block
  echo "$(date -u +%FT%TZ) $tag $* $(uptime)" >>"$out/order.log"
  "$g" "$guest" env "$@" bash /scripts/vm/query.sh "$guest" "$treatment" "$block" >"$out/$tag.csv" 2>"$out/$tag.log"
  echo "$tag complete"
}
trial apple original 1 CASES='original37:8 original38:8' ROUNDS=7
trial control default 1
trial control small 1 DUCK_ONLY=1
trial apple default 1
trial apple default 2
trial control small 2 DUCK_ONLY=1
trial control default 2
trial apple original 2 CASES='original38:8 original37:8' ROUNDS=7
