#!/bin/bash
# Four-worker control for four vCPUs. Keep both release images unchanged.
# Only the two existing MOV X9, #8 worker cap instructions become MOV X9, #4.
set -euo pipefail
export LC_ALL=C
sed 's/090180d2 3601969a/890080d2 3601969a/g' .build/shared.hex > .build/four.hex
.tools/zero pack --file .build/four.hex --out .build/binset/sql-four --executable
python3 -B - <<'PY'
from hashlib import sha256
from pathlib import Path
import sys

sys.path.insert(0, 'tests/sql')
from kernel_offsets import Kernel

release=Path('.build/binset/sql-compact')
control=Path('.build/binset/sql-four')
expected=bytearray(release.read_bytes())
assert sha256(expected).hexdigest()=='16aedd848f3efb77f071e56a34ada2ffb1bb60ad0cce89edafd17b5c09897a63'
for off in (176 + 4428*4, Kernel(release).offset(4428)):
    assert expected[off:off+4]==bytes.fromhex('090180d2')
    expected[off:off+4]=bytes.fromhex('890080d2')
assert expected==control.read_bytes()
assert sha256(expected).hexdigest()=='0c53a17749ec5431aa02113db852fdbaaef18a052ab03a096209a8ec9c33d550'
PY
