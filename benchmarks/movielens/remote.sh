#!/bin/bash
set -euo pipefail
cd /tmp/ml32
[[ $1 =~ ^r2-[a-z0-9_-]+$ && ( $2 == orders || $2 == movie ) ]]
root="/inputs/ml32/$1"
test "$(sha256sum zero | cut -d' ' -f1)" = 16aedd848f3efb77f071e56a34ada2ffb1bb60ad0cce89edafd17b5c09897a63
test "$(sha256sum /store/parquet/duckdb | cut -d' ' -f1)" = d889f0b27a8f601ec6a83b76806509de8269c0d9f07966cd6d9460ef07a07627
test "$(sha256sum delta | cut -d' ' -f1)" = 14cc79c2e681567ead12ca968a59aceaf414bbbc4d7c57ed6c8fe0f3a2a25dfa
test "$(sha256sum ingest | cut -d' ' -f1)" = c73438a32d7e7ce6914015794f3b6ce870bf4c89933006e68bc963d6f00997a7
test "$(sha256sum keybuild | cut -d' ' -f1)" = 2dd428f1ff39217ed70400e2d290afefbd4347fd069f877d763a5aaf10604a98
if [[ ${3-} == build ]];then
  exec ./ingest <"$root/frames"
fi
dir=$(mktemp -d)
trap 'rm -rf "$dir"' EXIT
gcc -std=c11 -O2 -Wall -Wextra -Werror /scripts/movielens/remote.c -o "$dir/remote"
"$dir/remote" "$root" "$2"
