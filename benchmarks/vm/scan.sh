#!/bin/bash
# Replay the selected v31/v32 comparison with the existing Apple VM and Docker.
set -euo pipefail
cd "$(dirname "$0")/../.."
g=benchmarks/vm/guests.sh
out=$(mktemp -d .build/scan.XXXXXX)
echo "Saving results to $out"
bash tests/layout.sh >"$out/layout.log"
cp .build/monotonic .build/runtime-bin/
cp .build/v31 .build/runtime-bin/
.tools/zero pack --file benchmarks/sampler-v31.hex --out .build/profile31 --executable >/dev/null
cp .build/profile31 .build/runtime-bin/
.tools/zero pack --file experiments/snappy-bytes.hex --out .build/runtime-bin/snappy-bytes --executable >/dev/null
"$g" apple bash /scripts/vm/scan_profile.sh >"$out/pcs.csv" 2>"$out/profile.log"
.venv/bin/python benchmarks/filtered_report.py "$out/pcs.csv" scan >"$out/profile.md"
"$g" apple bash /scripts/vm/scan_groups.sh >"$out/groups.csv" 2>"$out/groups.log"
"$g" docker
trap 'docker stop -t 2 zpar-diagnostic >/dev/null || true' EXIT
"$g" control bash /scripts/vm/stage.sh control >"$out/docker-stage.log"
for rt in apple control; do bash benchmarks/vm/holdout.sh "$rt" "$out"; done
cases=(taxi regions lineitem Title URL MobilePhoneModel original37 original38 Q37 Q38
  {URL,Title,many,spread}-dense-SNAPPY-count {URL,Title}-sparse-SNAPPY-count
  {URL,Title}-dense-SNAPPY-group)
trial() {
  local rt=$1 tag=$2
  "$g" "$rt" env ROUNDS=9 CASES="${cases[*]}" bash /scripts/vm/scan_trials.sh "$rt" snappy-bytes \
    >"$out/$tag.csv" 2>"$out/$tag.log"
}
trial apple apple-bytes
trial control control-bytes
reverse=()
for ((i=${#cases[@]}-1;i>=0;i--)); do reverse+=("${cases[i]}"); done
cases=("${reverse[@]}")
trial apple apple-reverse
.venv/bin/python benchmarks/vm/scan_report.py "$out" >"$out/tables.md"
