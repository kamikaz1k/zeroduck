#!/bin/bash
# Pack the standalone reader. With --native, skip host adapter setup.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ $# == 0 || ( $# == 1 && $1 == --native ) ]] || {
  echo 'Usage: bash examples/setup.sh [--native]' >&2
  exit 2
}
version=v0.14.1
case $(uname -sm) in
  'Darwin arm64') platform=darwin-arm64; sha=1e5abd9acce99bffdf68bba3534daf2b4dbf4c4887ecf45c4e5f5bda410c0d7f ;;
  'Darwin x86_64') platform=darwin-x64; sha=c1308f28bf7003da97035c5f354332a7f902d58751c60c7e4564d6a7eb407616 ;;
  'Linux aarch64') platform=linux-arm64; sha=e89478d5ba317b238b152fa5b33ff929cd6a267f759ca5562752f8c2dcb52931 ;;
  'Linux x86_64') platform=linux-x64; sha=e2cbc983ccf9f283227496b99cbb521d5bf31438373c0be15cb9a157fd676483 ;;
  *) echo 'Use a glibc Linux or macOS host on ARM64 or x86-64.' >&2; exit 2 ;;
esac
asset=zero-$platform
verify() {
  if command -v sha256sum >/dev/null; then
    printf '%s  %s\n' "$sha" "$1" | sha256sum -c -
  else
    printf '%s  %s\n' "$sha" "$1" | shasum -a 256 -c -
  fi
}
mkdir -p .tools
if [[ ! -e .tools/zero && ! -L .tools/zero ]]; then
  tmp=$(mktemp -d .tools/setup.XXXXXXXX)
  trap 'rm -f "$tmp/$asset"; rmdir "$tmp"' EXIT
  if command -v gh >/dev/null && gh auth status >/dev/null 2>&1; then
    gh release download "$version" -R vercel-labs/zerolang -p "$asset" -D "$tmp"
  else
    curl -fsSL --proto '=https' --proto-redir '=https' \
      "https://github.com/vercel-labs/zerolang/releases/download/$version/$asset" -o "$tmp/$asset"
  fi
  verify "$tmp/$asset"
  chmod +x "$tmp/$asset"
  ln "$tmp/$asset" .tools/zero
fi
verify .tools/zero
[[ -x .tools/zero ]] || { echo 'The existing .tools/zero is not executable.' >&2; exit 2; }
bash engine/sql/native/build.sh
echo 'Ready for Linux ARM64. Run bin/zeroduck -q "SELECT count(*) FROM t" examples/orders.parquet'
if [[ ${1:-} == --native ]]; then exit 0; fi
if [[ $platform != linux-arm64 ]]; then
  docker version --format 'Using Docker {{.Server.Version}}'
  image=rust:1.90-slim-bookworm
  if [[ $(docker image inspect --format '{{.Architecture}}' "$image" 2>/dev/null || true) != arm64 ]]; then
    docker pull --platform linux/arm64 "$image"
  fi
fi
echo 'For the interactive prompt, run ./zeroduck'
