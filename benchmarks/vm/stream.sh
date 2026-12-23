#!/bin/bash
set -euo pipefail
gcc -std=gnu11 -O3 -Wall -Werror -Wextra -fno-builtin-memcpy -fno-builtin-memset -march=armv8.1-a /scripts/vm/stream.c -o /tmp/streams
sha256sum /tmp/streams /lib/aarch64-linux-gnu/libc.so.6 >&2
grep -m 1 Features /proc/cpuinfo >&2
/tmp/streams
