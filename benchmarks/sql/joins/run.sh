#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../../.."
out=${1:-$(mktemp -d .build/sql-join-bench.XXXXXXXX)}
rounds=${2:-12}
suite=${3:-cases}
case "$suite" in
  cases|placements|holdout|profile-layout|profile-filtered|profile-scalar|profile-skew) ;;
  *) exit 2 ;;
esac
mkdir -p "$out" .build/vm-input
echo "$out"
[[ ! -e $out/fixtures.sha256 && $rounds =~ ^[0-9]+$ ]] || exit 2
stage=$(mktemp -d .build/vm-input/sql-join.XXXXXXXX)
trap 'rm -rf "$stage"' EXIT
chmod 755 "$stage"
.venv/bin/python benchmarks/sql/joins/fixtures.py "$stage" > "$out/fixtures.sha256"
cp "$out/fixtures.sha256" "$stage/"
cp "${SQL_READER:-.build/zeroduck-joins}" "$stage/reader"
if [[ -n ${HASH_READER:-} ]]; then cp "$HASH_READER" "$stage/base"; fi
if [[ $suite == profile-* ]]; then
  .venv/bin/python benchmarks/sql/joins/profile/panels.py "$stage" "${suite#profile-}" > "$out/rows.csv"
  cp "$stage/profile.tsv" "$stage/profile-answers.txt" "$out/"
  suite=profile
elif [[ $suite != cases ]]; then
  .venv/bin/python "benchmarks/sql/joins/$suite.py" --manifest > "$out/$suite.tsv"
  cp "$out/$suite.tsv" "$stage/"
fi
if ((rounds)); then
  benchmarks/vm/guests.sh apple bash /scripts/sql/check_inputs.sh >"$out/inputs.log"
fi
for direction in forward reverse; do
  tag=joins-$direction
  echo "Starting $tag"
  .venv/bin/python benchmarks/vm/host_memory.py "$out/$tag-host.csv" "$tag" \
    benchmarks/vm/guests.sh apple bash /scripts/sql/joins/guest.sh \
      "/inputs/${stage##*/}" "$direction" "$rounds" "$suite" >"$out/$tag.csv" 2>"$out/$tag.log"
  tail -1 "$out/$tag.log"
  if (( ! rounds )); then break; fi
done
