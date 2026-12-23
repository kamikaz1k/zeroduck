"""Apple Silicon hardware test only. Never load user-supplied instructions."""
import ctypes as c
import hashlib
import json
import mmap
import platform
from pathlib import Path
import struct
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
DIGEST = "e8b51687068635527961a28a792a50b2061123b4d3cf76cadd554a0d94077b69"
if platform.system() != "Darwin" or platform.machine() != "arm64":
    raise SystemExit("Requires Apple Silicon")
code = bytes.fromhex((ROOT / "kernels/count_ge.hex").read_text())
if hashlib.sha256(code).hexdigest() != DIGEST:
    raise SystemExit("Kernel differs from the reviewed test fixture")
report = json.loads(subprocess.check_output([
    ROOT / ".tools/zero", "verify-leaf", "--target", "linux-aarch64",
    "--hex", code.hex()]))
if not report["ok"] or report["leaf"]["sha256"] != "sha256:" + DIGEST:
    raise SystemExit("Verification failed")

lib = c.CDLL(None, use_errno=True)
page = mmap.mmap(-1, mmap.PAGESIZE, flags=mmap.MAP_PRIVATE | mmap.MAP_ANON)
page.write(code)
address = c.c_void_p(c.addressof(c.c_char.from_buffer(page)))
lib.sys_icache_invalidate(address, c.c_size_t(len(code)))
if lib.mprotect(address, c.c_size_t(len(page)), mmap.PROT_READ | mmap.PROT_EXEC):
    raise OSError(c.get_errno(), "mprotect")
count = c.CFUNCTYPE(c.c_uint64, c.c_void_p, c.c_size_t)(address.value)
for cutoff in (-2**63, -1, 0, 1, 2**63 - 1):
    for values in ([], [-2**63, -1, 0, 1, 2**63 - 1], list(range(-255, 256))):
        data = struct.pack(f"<{1+len(values)}q", cutoff, *values)
        if count(data, len(data)) != sum(v >= cutoff for v in values):
            raise ValueError("native mismatch")

# 200,000 distinct 4,008-byte records. Populate before timing.
record = struct.pack("<501q", 0, *range(-250, 250))
records = 200_000
buffer = record * records
base = c.cast(c.c_char_p(buffer), c.c_void_p).value
start = time.perf_counter()
matches = sum(count(base + offset, len(record))
              for offset in range(0, len(buffer), len(record)))
elapsed = time.perf_counter() - start
if matches != 50_000_000:
    raise ValueError(matches)
print(json.dumps(dict(rows=100_000_000, matches=matches, seconds=elapsed,
                      calls=records, sha256=DIGEST)))
