#!/bin/bash
# Untimed negative control. Replace just the 24 changed words with
# unconditional branches to s60 (normal status 2, no output). Every
# jump target and every unchanged byte is checked in promotion.py.
set -euo pipefail
cd "$(dirname "$0")/../../.."
out=${1:?choose a fresh scratch directory}
mkdir -p "$out"
bash engine/sql/join/source.sh --buffered | sed '
  /^; j776\./,/^; j780\./s/f0000014/32f5ff17/
  /^; j877\./,/^; j896\./c\
; j877..891. Reject before appending or flushing a row.\
 cff4ff17 cef4ff17 cdf4ff17 ccf4ff17\
 cbf4ff17 caf4ff17 c9f4ff17 c8f4ff17\
 c7f4ff17 c6f4ff17 c5f4ff17 c4f4ff17\
 c3f4ff17 c2f4ff17 c1f4ff17 1f2003d5\
 1f2003d5 1f2003d5 1f2003d5
  /2b014491 ceffff17/s/ceffff17/9df4ff17/
  /82010bcb b3ffff17/s/b3ffff17/7ff4ff17/
  /a05e40f9 c16b84d2 7f4100f1 2090809a 0dffff17/c\
 42f4ff17 41f4ff17 40f4ff17 3ff4ff17 3ef4ff17 1f2003d5
  /e7e1ff17 e1feff54/s/e7e1ff17/59efff17/
' > "$out/guard.hex"
.tools/zero pack --file "$out/guard.hex" --out "$out/guard" --executable
