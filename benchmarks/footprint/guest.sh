#!/bin/bash
# Read-only project mounts. All temporary executable copies are guest-local.
set -euo pipefail
export LC_ALL=C HOME=/tmp
stage=$1
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
exec 3>&1
exec >&2
tar -xf "$stage/qemu-bin.tar" -C "$tmp"
cp "$stage"/{qemu-plugin.h,reader} "$tmp/"
chmod +x "$tmp/reader"
cp "$stage"/fixtures/*.parquet "$tmp/"
(
  cd "$tmp"
  sha256sum --quiet -c /scripts/results/sql-joins/repeat/fixtures.sha256
  sha256sum reader usr/bin/qemu-aarch64 qemu-plugin.h
)
sha256sum ./duckdb /binset/sql-release
echo "d889f0b27a8f601ec6a83b76806509de8269c0d9f07966cd6d9460ef07a07627  duckdb
4de0bc974a0ce1ee0512e68441bd04331fee748b6222476e6bde294371e7d8ca  /binset/sql-release
8cd67b20ac38fdcf9e8f57ccb9611c93e155dc25eee928ce92425f2808a38921  $tmp/reader" | sha256sum --quiet -c -
bash /scripts/sql/check_inputs.sh >"$tmp/inputs"
LD_LIBRARY_PATH="$tmp/usr/lib/aarch64-linux-gnu" "$tmp/usr/bin/qemu-aarch64" --version
gcc -O3 -Wall -Werror -I"$tmp" -fPIC -fvisibility=hidden -shared -pthread \
  /scripts/footprint/count.c -o "$tmp/count.so"
bash /scripts/footprint/calibrate.sh "$tmp"
part=1
for subset in "taxi join-supplier1 join-nation1 join-small-groups join-random-groups join-ordered-groups adcount lineitem URL" \
              "join-taxi join-taxi-multi join-taxi-groups join-lineitem join-lineitem-groups join-clickbench join-supplier10 join-nation10 join-small join-random join-ordered join-miss join-miss-groups"; do
  read -ra cases <<<"$subset"
  backward=()
  for q in "${cases[@]}"; do backward=("$q" "${backward[@]}"); done
  bash /scripts/footprint/trace.sh "$tmp" "$part" "${cases[@]}"
  bash /scripts/footprint/trace.sh "$tmp" "$((part+1))" "${backward[@]}"
  part=$((part+2))
done
bash /scripts/footprint/control.sh "$tmp"
tar -czf - -C "$tmp" p1 p2 p3 p4 full.test window.test >&3
