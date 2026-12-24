# Reproduce the instruction counts

[Findings](../results/footprint/README.md) · [Dashboard](../../PROGRESS.html#dispatch) · [All dispatch counts](../results/footprint/counts.csv)

## Offline check

From the repository root, use Python 3.11 or newer with the standard library.

```sh
python3 -B benchmarks/footprint/report.py
python3 -B benchmarks/footprint/concentration.py
python3 -B benchmarks/footprint/report.py --out benchmarks/results/footprint/replay
python3 -B benchmarks/footprint/concentration.py --out benchmarks/results/footprint/replay
python3 -B tests/check_footprint.py
```

The first command checks the [compressed archive](../results/footprint/traces.json.xz),
reconstructs each profile and verifies its original SHA-256, including
per-worker totals. It validates the static code ranges, checks the
calibration answers and recomputes all paired time ratios from the native
CSVs. The second replays attribution against the six nonoverlapping
[symbol spans](../results/footprint/functions.json). When the exact
DuckDB CLI exists in `.build/runtime-bin`, both also re-read its ELF
tables. Without it they use the saved section and symbol metadata. The
checks do not run the database. The tests independently expand each
frequency distribution, verify all three thresholds and reject five
intentionally changed profiles.

## How to read the evidence

Each collection covers 22 statements, with two trials per engine. All 18 join statements
use the 82,576-byte reader (`sql`) and DuckDB (`duck`). Four single-table
scans also run on the frozen 57,008-byte reader (`old`). That gives 96
profiles per collection. Both use the same 496 native timing pairs. The query order is reversed within
each of two batches for the second set of traces.

- [counts.csv](../results/footprint/counts.csv) gives distinct main
  executable addresses, addresses visited once, and the smallest number
  of addresses accounting for 50%, 90% or 99% of main-image dispatches.
  `main + external = total`. The `plan` and `kernel` columns isolate
  the added join code, with `_pcs` counting distinct addresses.
- Each trace row repeats the same native timing comparison for its
  statement. Use the comparison once. The two traces have no associated
  latency. A native ratio above one favors ZeroDuck. The older reader
  is an instruction-count control with no corresponding two-way time.
- The archive is XZ-compressed JSON. In each profile, `runs` contains
  triples of skipped four-byte slots, consecutive slots and dispatches
  per slot. Start at the executable load segment's virtual address.
  Advance past the gap, apply the count to each consecutive slot, then
  continue at the following slot. `external` is the combined count outside
  that segment. No machine code, library contents or table data are stored.
- The [function table](../results/footprint/functions.csv) covers selected
  ELF ranges, including inlined code. Entries do not sum to the total.
  [concentration.py](concentration.py) verifies that each prefix resolves
  to one function and that no other sized function overlaps that range
  when the original binary is available.

## Collect independent traces

The [Apple guest](../vm/README.md) needs the original 140 data files,
the pinned CLI and the old reader at `/binset/sql-release`. Prepare the
[60 join inputs](../sql/README.md#repeat-the-sql-joins) first. The scripts
reuse that setup. No new software is installed in the data guest.

```sh
bash benchmarks/footprint/tools.sh
bash benchmarks/footprint/run.sh
```

The [tool fetch](tools.sh) downloads the QEMU header and extracts Debian's
signed-repository packages in a disposable Docker container without data
mounts. The pinned header is [QEMU 7.2.22](https://github.com/qemu/qemu/blob/v7.2.22/include/qemu/qemu-plugin.h).
The package mirror can move forward. The recorded Linux ARM64
`qemu-aarch64` version was Debian `1:7.2+dfsg-7+deb12u18+b3`, SHA-256
`42e919aab908bcfca2d12810e0b59f5e30a6d2cd7276b22f848990971097e4b1`.
The compiler was GCC 12.2.0. A different tools directory containing
`qemu-plugin.h` and `qemu-bin.tar` can be passed to `run.sh`.
Both scripts assume the layout of Debian Bookworm on ARM64 and plugin
API version 1.

The [host driver](run.sh) produces a fresh directory under `.build`.
Its `results/` directory contains the new counts. To include the
per-function tables, run `python3 -B benchmarks/footprint/concentration.py
--capture --out PATH/results` with the directory printed by the driver
in place of `PATH`.
The [guest driver](guest.sh) verifies input and executable identities.
The [counter](count.c) runs outside both engines. It registers a QEMU
callback for each ARM64 instruction dispatched under the Neoverse N1
CPU model. ZeroDuck's forked workers get separate rows in a shared
counter array. DuckDB uses a row per active QEMU virtual CPU index,
including helper threads. Those indices are unrelated to the configured
SQL thread count. Write markers bracket one warmed statement. The two
`.print` lines emit 613 and 727 bytes including newlines. Result bytes
go to a separate file and must equal the warmup and the frozen digest.

The [calibration](calibrate.c) exercises the same instrumentation using
a three-instruction loop. Eight children process 36,000 iterations plus
16 in the parent, with ten returns. Eight concurrent threads perform
36,000 iterations within the marker window, with eight returns. The two
out-of-window calls must contribute nothing. Both modes check exact
counts for all three addresses.

The SQL readers, including their launch behavior, are unchanged. The C
code here is for measuring and checking the profiler. The model, guest
scheduling, allocator activity and CLI buffering can affect counts. Use
the [native harness](../sql/README.md) to measure speed.
