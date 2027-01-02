#!/bin/bash
# Only for a clean GitHub-hosted VM. No secret, dataset cache or global cache drops.
set -euo pipefail
[[ ${GITHUB_ACTIONS:-} == true && ${RUNNER_ENVIRONMENT:-} == github-hosted ]]
[[ $(uname -sm) == "Linux aarch64" && $(nproc) -ge 4 ]]
export LC_ALL=C
df -h . /tmp
lscpu
if (( $(df -B1 --output=avail . | tail -1) < 25*1024**3 )); then
  echo "Need at least 25 GiB free for original data, projections, tools and scratch." >&2
  exit 1
fi
mkdir -p .build/{hosted,export,real/hits}
W=$(mktemp -d /tmp/zd-node-run.XXXXXXXX)
printf '%s\n' "$W" > .build/hosted-work
mkdir "$W"/{home,tmp,joins}
cp examples/orders.parquet "$W/"
bash examples/setup.sh --native
# Keep preregistered control runs on their original reader.
case ${EXPERIMENT:-} in
  holdout|spacing)
    mkdir "$W/.build"
    image=.build/zeroduck-text
    bash engine/sql/join/source.sh --text > .build/hosted.hex
    .tools/zero pack --file .build/hosted.hex --out "$W/$image" --executable ;;
  *)
    mkdir "$W/bin" "$W/engine"
    image=bin/zeroduck
    cp "$image" "$W/bin/"
    cp engine/repl.sh "$W/engine/" ;;
esac
cc -std=c11 -O2 -Wall -Wextra -Werror -o "$W/measure" benchmarks/single_node/measure.c
get() {
  curl -fsSL --retry 3 --proto '=https' --proto-redir '=https' "$1" -o "$W/$2.tgz"
  echo "$3  $W/$2.tgz" | sha256sum -c -
  tar xzf "$W/$2.tgz" -C "$W" "$2"
}
get https://github.com/duckdb/duckdb/releases/download/v2.0.1/duckdb-cli-linux-arm64.tar.gz \
  duckdb 84e37891fcc45c887e30220f51a4914995cd8174139e87f8efd311ac83c956a7
get https://github.com/nicosuave/iceblood/releases/download/v0.5.0/iceblood-0.5.0-linux-arm64.tar.gz \
  iceblood cdf927b53278f62f448a23f17886f7c46cf1bd20918c5a4ea2ebd3fdc7b32f8d
(cd "$W" && sha256sum -c - <<'SUMS'
d889f0b27a8f601ec6a83b76806509de8269c0d9f07966cd6d9460ef07a07627  duckdb
da7b198951eeff262fa027b39280d5ef0a50ca22ca75789640141595cd6619b2  iceblood
SUMS
sha256sum "$image")
# The SQL uses both absolute and relative paths. Use real directories.
sudo mkdir -p /store
sudo mkdir /store/parquet
sudo chown "$(id -u):$(id -g)" /store/parquet
bash benchmarks/hosted/measure.sh smoke
