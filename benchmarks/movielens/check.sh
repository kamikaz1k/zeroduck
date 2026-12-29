#!/bin/bash
set -euo pipefail
cd /tmp/ml32
cp /inputs/ml32/{build,probe,pbuild,fold} .
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for path in /inputs/ml32/audit/{u32,m32,u128,u1,test*}; do
    name=${path##*/}
    if [[ $name == test* ]]; then
        ./build "$path"/*.keys >"$tmp/actual.zdi"
    else
        cp "$name.zdi" "$tmp/actual.zdi"
    fi
    (cd "$tmp" && sha256sum --quiet -c "$path/index.sha256")
    timeout 20 ./probe "$tmp/actual.zdi" <"$path/frames" >"$tmp/actual.out"
    (cd "$tmp" && sha256sum --quiet -c "$path/probe.sha256")
    echo "verified $name"
done
fail2(){
  status=0
  timeout 5 "$@" >"$tmp/out" || status=$?
  [[ $status == 2 && ! -s "$tmp/out" ]] || { echo "unexpected status: $status for $*" >&2; exit 1; }
}
for row in '9999999999,1' '2147483648,1' '-2147483649,1' '1,abc' '1,' '+0,3' 'x' '-' 'NULLX,1'; do
    printf '%s\n' "$row" >"$tmp/bad"; fail2 ./build "$tmp/bad"
done
fail2 ./build
fail2 ./build /inputs/ml32/audit/test256/*.keys "$tmp/bad"
fail2 ./build "$tmp/missing"
head -c 10 u32.zdi > "$tmp/trunc"; fail2 ./probe "$tmp/trunc"
head -c 350 u32.zdi > "$tmp/length"; fail2 ./probe "$tmp/length"
printf 'x' | fail2 ./probe u32.zdi
printf '%068d' 0 | fail2 ./probe u32.zdi
printf 'ZDK0' >"$tmp/bad";fail2 ./fold "$tmp/bad"
printf 'ZDK1x' >"$tmp/bad";fail2 ./fold "$tmp/bad"
printf '\004\000\000\000%.0s' {1..8} >"$tmp/frames"
./pbuild "$tmp/frames" >"$tmp/empty"
[[ $(wc -c <"$tmp/empty") == 16 && $(head -c4 "$tmp/empty") == ZDP1 ]]
for n in 0 1 3 4 28 31;do
    head -c "$n" "$tmp/frames" >"$tmp/bad"; fail2 ./pbuild "$tmp/bad"
done
for first in '\001' '\003' '\005' '\010' '\374';do
    printf '%b' "$first" >"$tmp/bad";tail -c +2 "$tmp/frames" >>"$tmp/bad";fail2 ./pbuild "$tmp/bad"
done
cat "$tmp/frames" "$tmp/frames" >"$tmp/bad";fail2 ./pbuild "$tmp/bad"
echo "verified rejection paths"
