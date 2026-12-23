#!/bin/bash
# Local Linux ARM64 trials. Requires DuckDB CLI, taxi 01–08 and all ClickBench shards.
set -euo pipefail
cd "$(dirname "$0")/.."
out=$(mktemp -d .build/numeric.XXXXXX)
echo "Results in $out"
tests/layout.sh
for spec in engine/table-v26:v26 benchmarks/sampler-v26:profile26 experiments/numeric-unfused:unfused experiments/numeric-fused:fused experiments/byte-length:length; do
  .tools/zero pack --file "${spec%:*}.hex" --out ".build/${spec#*:}" --executable >/dev/null
done
sandbox=(docker run --rm --network none --read-only --cap-drop=ALL --security-opt=no-new-privileges
  --user 65534:65534 --platform linux/arm64 -v "$PWD/.build:/bench:ro" -v "$PWD/benchmarks:/scripts:ro"
  -w /bench --pids-limit=128)
large=("${sandbox[@]}" --mount type=volume,destination=/tmp --memory=5g --memory-swap=5g rust:1.90-slim-bookworm)
small=("${sandbox[@]}" --tmpfs /tmp:rw,size=256m,mode=1777 --memory=3g rust:1.90-slim-bookworm)
trial() {
  local name=$1 suite=$2
  shift 2
  "${large[@]}" env "$@" bash /scripts/join_trials.sh time "columns$suite" >"$out/$name.csv" 2>"$out/$name.log"
  .venv/bin/python benchmarks/measure_summary.py "$out/$name.csv"
}
case ${1:-all} in
  profile|all)
    "${large[@]}" bash /scripts/pressure.sh >"$out/pressure.csv" 2>"$out/pressure.log"
    .venv/bin/python benchmarks/pressure_report.py "$out" | tee "$out/profile.md"
    "${large[@]}" bash -c 'cd real; export HOME=/tmp; /bench/duckdb -batch -bail -csv < /scripts/composite_size.sql' >"$out/size.csv"
    ;;
  numeric|keys|urls|apache) ;;
  *) echo 'Expected profile, numeric, keys, urls, apache or all' >&2; exit 2 ;;
esac
if [[ ${1:-all} == numeric || ${1:-all} == all ]]; then
  .venv/bin/python benchmarks/numeric_data.py >"$out/projection.log"
  "${small[@]}" env COMPARE_READER=unfused NUMERIC_READER=fused bash /scripts/join_trials.sh time columnsDoubleNumeric >"$out/fused.csv" 2>"$out/fused.log"
  "${small[@]}" env NUMERIC_READER=length bash /scripts/join_trials.sh time columnsDoubleNumeric >"$out/release.csv" 2>"$out/release.log"
  .venv/bin/python benchmarks/measure_summary.py "$out/fused.csv" "$out/release.csv"
fi
if [[ ${1:-all} == keys || ${1:-all} == all ]]; then
  trial composite DistinctGroupsComposite FULL=1 CLICK_READER=unfused
  trial tag100 DistinctGroups100 GROUP_QUERY=Q14 CLICK_READER=length COMPARE_READER=fused
  trial tag-small DistinctGroupsBounded CLICK_READER=length COMPARE_READER=fused
  trial tag-pairs DistinctGroupsComposite FULL=1 CLICK_READER=length COMPARE_READER=fused
fi

if [[ ${1:-all} == urls || ${1:-all} == all ]]; then
  "${large[@]}" bash /scripts/url_capacity.sh >"$out/url-size.csv" 2>"$out/url-size.log"
  trial tag-url DistinctGroupsURL CLICK_READER=length COMPARE_READER=fused
  "${large[@]}" env PASSES=8 bash /scripts/url_full.sh >"$out/url-full.csv" 2>"$out/url-full.log"
fi

if [[ ${1:-all} == apache || ${1:-all} == all ]]; then
  "${sandbox[@]}" --tmpfs /tmp:rw,size=256m,mode=1777 --memory=1g rust:1.90-slim-bookworm bash /scripts/apache.sh >"$out/apache.tsv"
  .venv/bin/python tests/check_apache.py "$out/apache.tsv"
fi
