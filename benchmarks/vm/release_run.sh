#!/bin/bash
# Preserve the raw runs, exact timing scripts and one cross-panel audit.
set -euo pipefail
# Load the whole driver before starting a panel. Edits for the next run
# cannot change the remaining commands in a multi-minute campaign.
run_campaign() {
cd "$(dirname "$0")/../.."
reader=${READER:?Specify a staged reader, for example READER=v46}
tag=${TAG:-$reader}
[[ $reader =~ ^v[0-9]+$ && $reader != v32 && $tag =~ ^v[0-9]+(-[a-z0-9-]+)?$ ]]
[[ ${WARM_ONLY:-0} == 0 || ( ${WARM_ONLY:-0} == 1 && $tag != "$reader" ) ]]
dest=${1:?Specify the result directory}
mkdir -p "$dest"
root="$dest/$tag"
drivers="$root-drivers"
# A completed run must always be reproducible with its own scripts.
if [[ ! -e $drivers ]]; then
  mkdir -p "$drivers/benchmarks/vm"
  cp benchmarks/vm/{scan_cases,scan_trials,clock}.sh "$drivers/benchmarks/vm/"
  cp benchmarks/runtime_cases.sh "$drivers/benchmarks/"
fi
audit=()
panel() {
  local mode=$1 suffix=$2 rounds=$3 compare=$4 label=$5
  local path="$root-$suffix" dir file log
  local checks=(a.csv b.csv a.log b.log a-stats.csv b-stats.csv drivers.sha256 environment.log)
  local io=(--base)
  local baseline=$reader
  [[ $compare == 0 ]] || baseline=v32
  [[ $mode != cold ]] || io=(--cold --base)
  if [[ -f $path.md && ${RESUME:-0} == 1 ]]; then
    for file in "${checks[@]}" load.csv io.md; do test -s "$path-$file"; done
    echo "Rechecking previously completed $suffix"
  else
    for file in "${checks[@]}" load.csv io.md; do test ! -e "$path-$file"; done
    test ! -e "$path.md"
    log=$(mktemp ".build/record-$tag-$suffix.XXXXXX")
    echo "$tag $mode, $rounds rounds per order, log in $log"
    COMPARE=$compare READER=$reader ROUNDS=$rounds bash benchmarks/vm/goal.sh "$mode" >"$log" || {
      tail -5 "$log" >&2
      exit 1
    }
    read -r dir <"$log"
    [[ $dir == .build/goal-"$mode".* && -d $dir ]]
    (cd "$drivers" && shasum -a 256 -c "$OLDPWD/$dir/drivers.sha256")
    for file in "${checks[@]}"; do cp "$dir/$file" "$path-$file"; done
    cp "$dir/host-load.csv" "$path-load.csv"
    .venv/bin/python benchmarks/vm/goal_io.py "${io[@]}" "$baseline" \
      "$path-a.csv" "$path-b.csv" >"$path-io.md"
    sed -e "s/\\[a\\](a.csv)/[$tag-$suffix-a]($tag-$suffix-a.csv)/g" \
        -e "s/\\[b\\](b.csv)/[$tag-$suffix-b]($tag-$suffix-b.csv)/g" \
        "$dir/report.md" >"$path.md"
  fi
  (cd "$drivers" && shasum -a 256 -c "../$tag-$suffix-drivers.sha256" >/dev/null)
  grep -E 'geometric mean|ratio of summed' "$path.md" || tail -6 "$path.md"
  audit+=(--panel "$label" "$path-a.csv" "$path-b.csv")
}
panel expanded expanded 8 0 "Apple expanded"
panel apple direct 10 0 "Apple local"
if [[ ${WARM_ONLY:-0} == 0 ]]; then
  panel docker docker 6 1 "Docker host files with v32"
  panel apple-host mounted 4 0 "Apple host files"
  panel cold cold 4 0 "Apple cold files"
fi
.venv/bin/python benchmarks/vm/goal_audit.py "$reader" --bindir .build/runtime-bin \
  "${audit[@]}" >"$root-audit.md"
head -11 "$root-audit.md"
}
run_campaign "$@"
