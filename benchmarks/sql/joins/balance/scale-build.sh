#!/bin/bash
# Produce 1-worker controls. The 4- and 8-worker images come from build.sh.
set -euo pipefail
cd "$(dirname "$0")/../../../.."
dir=${1:?balance directory}
mkdir -p "$dir/scale"
for name in files files-codec buffered-policy; do
  sed '/^; k1506\./,$ {
      /^; 4426 one shared path/,/^; 4432 keep parent/s/^090180d2$/290080d2/
    }' "$dir/$name-8.hex" > "$dir/scale/$name-1.hex"
  .tools/zero pack --file "$dir/scale/$name-1.hex" --out "$dir/scale/$name-1" --executable
done
.venv/bin/python -B - "$dir" > "$dir/scale/readers.txt" <<'PY'
from hashlib import sha256
from pathlib import Path
import sys
sys.path.insert(0, "benchmarks/sql/joins/balance")
from check import HEAD, LIMIT, SOURCES
if not __debug__:
    raise RuntimeError("Enable assertions")
base=Path(sys.argv[1])
known={n:h for h,n,_ in (l.split() for l in SOURCES.read_text().splitlines())}
for mode in ("files","files-codec","buffered-policy"):
    id=mode+"-1"
    raw=(base/"scale"/id).read_bytes()
    expected=bytearray((base/(mode+"-8")).read_bytes())
    assert sha256(expected).hexdigest()==known[mode]
    pos=HEAD+4*4428
    assert expected[pos:pos+4]==bytes.fromhex("090180d2")
    expected[pos:pos+4]=bytes.fromhex("290080d2")
    assert len(raw)==LIMIT and raw==expected
    print(sha256(raw).hexdigest(),id,len(raw))
PY
