#!/bin/bash
# Fresh run from the repository root. Keep the output separate from the archive.
set -euo pipefail
cd "$(dirname "$0")/../../../.."
p=benchmarks/sql/joins/balance
mkdir -p .build/vm-input
out=${1:-$(mktemp -d .build/balance.XXXXXXXX)}
echo "$out"
mkdir -p "$out"
[[ ! -e "$out/readers.txt" ]] || exit 2
staged=$(mktemp -d .build/vm-input/balance.XXXXXXXX)
chmod 755 "$staged"
guest=
function end_balance_run() {
    if [[ $guest =~ ^/tmp/join-balance\.[a-zA-Z0-9]+$ ]]; then
        benchmarks/vm/guests.sh apple rm -rf -- "$guest"
    fi
    rm -rf -- "$staged"
}
trap end_balance_run EXIT
.venv/bin/python -B benchmarks/sql/joins/fixtures.py "$staged" > "$staged/fixtures.sha256"
.venv/bin/python -B benchmarks/sql/joins/holdout.py --manifest > "$staged/holdout.tsv"
.venv/bin/python -B "$p/layouts.py" "$staged"
bash benchmarks/sql/joins/profile/build.sh "$staged/source" > "$out/pack.log"
.venv/bin/python -B benchmarks/sql/joins/profile/check.py "$staged/source" > "$out/build.log"
bash "$p/build.sh" "$staged/source" "$staged" >> "$out/pack.log"
bash "$p/usage.sh" "$staged" >> "$out/pack.log"
bash "$p/scale-build.sh" "$staged" >> "$out/pack.log"
bash "$p/partials-build.sh" "$staged" >> "$out/pack.log"
bash "$p/caps-build.sh" "$staged" >> "$out/pack.log"
cp "$staged"/{caps.tsv,first.csv,caps-reader.txt} "$out/"
cp "$staged/partials/readers.txt" "$out/partial-readers.txt"
cp "$staged/scale/readers.txt" "$out/scale-readers.txt"
cp "$staged"/{readers.txt,layout*,fixtures.sha256,holdout.tsv} "$out/"
cp "$staged/usage/readers.txt" "$out/usage-readers.txt"
guest=$(benchmarks/vm/guests.sh apple mktemp -d /tmp/join-balance.XXXXXXXX)
benchmarks/vm/guests.sh apple bash -euc '
    dir=$1
    src=$2
    cp "$src"/*.parquet "$src"/{fixtures.sha256,holdout.tsv,layout*,readers.txt} "$dir/"
    while read -r sig id size; do cp "$src/$id" "$dir/$id"; chmod u+x "$dir/$id"; done < "$src/readers.txt"
    cp -r "$src/usage" "$dir/"
    chmod u+x "$dir"/usage/*-8
    gcc -std=gnu11 -O2 -Wall -Wextra -Werror /scripts/sql/joins/balance/measure.c -o "$dir/measure"
    cp "$src/scale/readers.txt" "$dir/scale-readers.txt"
    while read -r sig id size; do cp "$src/scale/$id" "$dir/$id"; chmod u+x "$dir/$id"; done < "$dir/scale-readers.txt"
    gcc -std=gnu11 -O2 -Wall -Wextra -Werror /scripts/sql/joins/balance/scale.c -o "$dir/measure-scale"
    gcc -std=gnu11 -O2 -Wall -Wextra -Werror /scripts/sql/joins/balance/burst.c -o "$dir/measure-burst"
    cp "$src"/{caps.tsv,first.csv,caps-reader.txt,buffered-policy-2} "$dir/"
    chmod u+x "$dir/buffered-policy-2"
    gcc -std=gnu11 -O2 -Wall -Wextra -Werror /scripts/sql/joins/balance/caps.c -o "$dir/measure-caps"
    bash /scripts/sql/check_inputs.sh > "$dir/inputs.log"
    cat "$dir/inputs.log"
' _ "$guest" "/inputs/${staged##*/}" > "$out/inputs.log"
cmp "$out/inputs.log" benchmarks/results/sql-join-profile/claims/inputs.log
for tag in ${STUDIES:-profile-8 helpers-8 plain-8 profile-4 usage-8 layout-8 layout-4 scale partials burst layout-repeat caps-8}; do
    if [[ $tag == partials ]]; then
        benchmarks/vm/guests.sh apple bash /scripts/sql/joins/balance/partials.sh \
          "$guest" "/inputs/${staged##*/}" >"$out/partials.csv" 2>"$out/partials.log"
        tail -1 "$out/partials.log"
        continue
    fi
    width=${tag##*-}
    mode=${tag%-*}
    rounds=8
    if [[ $tag == layout-repeat ]]; then mode=layout; width=8; fi
    if [[ $tag == profile-8 || $tag == helpers-8 || $tag == caps-8 ]]; then rounds=12; fi
    mkdir "$out/$tag"
    for direction in forward reverse; do
        echo "$tag $direction"
        stem="$out/$tag/$direction"
        script=(guest.sh "$guest" "$mode" "$width" "$rounds" "$direction")
        if [[ $tag == scale || $tag == burst ]]; then script=(scale.sh "$guest" "$direction" "$tag"); fi
        if [[ $tag == caps-8 ]]; then script=(caps.sh "$guest" "$direction"); fi
        .venv/bin/python -B benchmarks/vm/host_memory.py "$stem-host.csv" "balance-${tag/layout-repeat/layout-8}-$direction" \
          benchmarks/vm/guests.sh apple bash /scripts/sql/joins/balance/"${script[@]}" > "$stem.csv" 2> "$stem.log"
        tail -1 "$stem.log"
    done
done
