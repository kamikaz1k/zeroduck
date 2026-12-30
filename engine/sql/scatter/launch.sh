#!/bin/bash
# Only the launcher knows about VM mounts. The native protocol uses no VM paths.
set -euo pipefail
root=$(cd "$(dirname "$0")/../../.." && pwd)
pin=$(cd "$(dirname "$1")" && pwd -P)/$(basename "$1")
shift
fail(){ echo "$*" >&2; exit 2; }
[[ -f $pin ]] || fail "Missing disk pin."
for f in partial gather plan schema.parquet empty.parquet; do
  [[ -s $root/.build/vm-input/remote/$f ]] || fail 'Prepare the scatter images. See benchmarks/scatter/README.md.'
done
if [[ $(uname -sm) == 'Linux aarch64' ]]; then
  export PYTHONPATH="$root/benchmarks/remote_stream:$root/benchmarks/movielens"
  exec python3 -B -S "$root/benchmarks/scatter/cli.py" --bin "$root/.build/vm-input/remote" --pin "$pin" "$@"
fi
mount=$(cd "$root/.build/vm-input" && pwd -P)
case "$pin" in
  "$mount"/*) ;;
  *) fail 'The Apple guest sees disk pins only under .build/vm-input/.' ;;
esac
rt=scatter-runtime/cpython-3.13.16-linux-aarch64-gnu/bin/python3.13
[[ -x $mount/$rt ]] || fail 'Prepare the Linux guest runtime. See benchmarks/scatter/README.md.'
exec container exec zerolang-parquet env PYTHONPATH=/scripts/remote_stream:/scripts/movielens \
  "/inputs/$rt" -B -S /scripts/scatter/cli.py --bin /inputs/remote --pin "/inputs/${pin#"$mount"/}" "$@"
