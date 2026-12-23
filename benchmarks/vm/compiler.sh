#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p .build/vm-input
for bundle in gcc clang; do
  docker run --rm --platform linux/arm64 rust:1.90-slim-bookworm bash -ec '
    apt-get update -qq >&2
    if [[ $1 == gcc ]]; then
      cd /tmp
      apt-get download g++-12 libstdc++-12-dev >&2
    else
      apt-get --no-install-recommends -y -d install clang-14 >/dev/null
      cd /var/cache/apt/archives
    fi
    tar cf - *.deb' _ "$bundle" >.build/vm-input/"$bundle".tar
done
