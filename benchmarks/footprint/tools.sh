#!/bin/bash
# Obtain the optional QEMU 7.2 linux-user tracer without installing it on
# the host or in the data guest. Only the throwaway download container
# contacts the Debian mirror. It has no checkout or data mounts.
set -euo pipefail
cd "$(dirname "$0")/../.."
dest=${1:-.build/trace-tools}
mkdir -p "$dest"
curl -fsSL https://raw.githubusercontent.com/qemu/qemu/v7.2.22/include/qemu/qemu-plugin.h -o "$dest/qemu-plugin.h"
echo "19f277b037d05a8bcb5069f2f81a465d177208e5903048a915c56627d4c3748e  $dest/qemu-plugin.h" | shasum -a 256 -c -
docker run --rm --cpus 2 --memory 900m --platform linux/arm64 --security-opt=no-new-privileges \
  rust:1.90-slim-bookworm bash -euc '
  printf "%s\n" "deb https://deb.debian.org/debian bookworm main" >/tmp/bookworm.list
  apt=(-o Dir::Etc::sourcelist=/tmp/bookworm.list -o Dir::Etc::sourceparts=-)
  apt-get "${apt[@]}" -qq update >&2
  apt-get "${apt[@]}" --download-only -y --no-install-recommends install qemu-user >&2
  mkdir /tmp/tools
  cd /tmp/tools
  for pkg in /var/cache/apt/archives/*.deb; do dpkg-deb -x "$pkg" .; done
  export LD_LIBRARY_PATH=usr/lib/aarch64-linux-gnu
  usr/bin/qemu-aarch64 --version >&2
  usr/bin/qemu-aarch64 -help | grep plugin >&2
  tar cf - usr/bin/qemu-aarch64 usr/lib/aarch64-linux-gnu
' >"$dest/qemu-bin.tar"
