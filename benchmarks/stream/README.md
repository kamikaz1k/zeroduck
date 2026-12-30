# Reproduce the streaming and spill study

[Measured results](../results/stream/README.md) · [Reader contract](../../engine/sql/stream/README.md) · [Scale plan](../../TPCH-PB-PLAN.md#streaming-and-spilling)

## Verify the saved run

From the project root, using only the Python standard library, run

```sh
python3 -B benchmarks/stream/report.py --check-dashboard
```

This recalculates the 32 medians from 168 timed rows, checks the status of
every warm-up and control, cross-checks answer digests and resource counters,
binds the proof and I/O reports to the measured binary and checks the static
chart data. Rerun the native suite to compare actual CSV bytes.

## Build and check locally

Use the [project tools](../../README.md#recreate-the-local-tools).
The shipped proof and I/O reports suffice for the layout gate. The second
block needs the [proof toolchain and Unicorn](../../verification/README.md#run-from-the-project-root).
All SQL work runs inside the packed Linux ARM64 programs. Python prepares
fixtures and references, checks evidence and runs the separate instruction
verification. [The C timer](meter.c) measures a fresh child with
`CLOCK_MONOTONIC` and `wait4`.

```sh
bash engine/sql/stream/build.sh --check
# Bundled files only. Requires Linux ARM64 or the desktop container runtime.
bash tests/sql/stream.sh
# Also check the ordinary SQL and positional images
bash tests/layout.sh
```

```sh
.venv/bin/python -B verification/stream_proofs.py --save .build/stream-proofs.json
.venv/bin/python -B verification/stream_io.py .build/zeroduck-stream --save .build/stream-io.json
```

The proofs check 12 local instruction sequences, 126 example inputs and a
negative control. The syscall model injects errors, bounded short transfers,
interruption, late output failures, a bad run header and invalid counts.
It requires a host that permits the Unicorn JIT. The default reader and
experimental stream image use separate build caches.

## Prepare the inputs

If the [TPC-H component study](../tpch/README.md#check-the-index-reader)
is already staged with the same tools, reuse `.build/vm-input/tpch-small`.
Otherwise follow its prerequisites, including the matching DuckDB TPCH
extension, and run this first. The earlier sample requires about 850 MiB
of host storage plus temporary generation space.

```bash
set -euo pipefail
bash benchmarks/tpch/pack.sh
.venv/bin/python -B benchmarks/tpch/layout.py
for stage in fixtures pages boundaries postings window; do
    .venv/bin/python -B "benchmarks/tpch/$stage.py"
done
```

Stage the additional fixtures on the host.

```sh
bash benchmarks/stream/prepare.sh
```

- [Generated SQL](fixtures.py) uses seed 1514427715, DuckDB 2.0.1 and
  PyArrow 26.0.1. It writes 361 answers, including independently calculated
  scalars and ranked counts, and the list files for each case. The sample
  mixes dictionary and plain encodings, V1/V2 data pages, uncompressed,
  Snappy and Zstandard payloads, reordered columns, filters, dropped rows,
  skew, runs around powers of eight, empty files, signed endpoints and NULLs.
- [The many-file fixture](many.py) writes an archive so the host share
  does not hold 65,537 directory entries. Each file contains a shared key
  once and three private keys 21 times each. Its measure numbers every
  row exactly once. The expected outputs come from those definitions.

## Execute inside Linux ARM64

Use an isolated working directory in a disposable guest. The recorded
Apple VM had 5 GiB of RAM. The scripts need Bash, GNU coreutils, `taskset`,
a C compiler, `/proc`, the Linux ARM64 DuckDB 2.0.1 CLI, a writable
filesystem supporting `O_TMPFILE`, and room for about 1 GiB and 70,000
files. Keep other workloads off the benchmark CPU. Mount
`.build/vm-input` at `/inputs` and `benchmarks` at `/scripts` read-only.
The optional arguments to [prepare-guest.sh](prepare-guest.sh) select
those staged inputs and the CLI. No external object store is involved.

```bash
set -euo pipefail
work=$(mktemp -d /tmp/zd-stream.XXXXXXXX)
cd "$work"
bash /scripts/stream/prepare-guest.sh /inputs/stream /inputs/tpch-small /store/parquet/duckdb
bash /scripts/stream/check.sh
for part in standard many paths lists; do
    CPU=0 bash /scripts/stream/bench.sh "$part"
done
printf 'Keep this directory for import: %s/report\n' "$work"
```

[Native validation](check.sh) checks the public launcher, reference
answers and the unchanged baseline, including both grouping refusals.
It exercises 65,537 different files with a permuted list and a 16-fd
limit, ranks all 1.5 million orders again in reverse file order, and
checks scratch exhaustion, malformed and truncated lists and late input
failures. It cancels two waiting readers through the CLI after observing
live unnamed scratch, then retries.

[The timed suite](bench.sh) rotates order after a round-zero warm-up.
Each successful run compares the complete result outside the clock.
`zN` sets the maximum non-NULL keys. `dN` sets DuckDB memory in MiB.
The process address limit is 3 GiB and the scratch limit is 256 MiB.
The disk modes are local. The harness refuses to overwrite an existing
benchmark subdirectory.

| Part | Purpose |
|---|---|
| `standard` | SF1, alternate layouts, filtered in-memory grouping, multiple spill budgets, signed and NULL keys |
| `many` | Unique tiny files with an arithmetic oracle and a direct DuckDB glob |
| `paths` | Counted lists containing a short repeated file name. One bounded million-path DuckDB attempt is reported separately. |
| `lists` | Compare the identical list with DuckDB `read_csv` → list variable → `read_parquet` for 49 and 65,537 distinct files |

## Import a fresh run

Copy the entire guest `report` directory into a fresh
`.build/stream-report` on the host. It should contain `native.json` and
four named subdirectories. Then run

```sh
.venv/bin/python -B benchmarks/stream/report.py --import-run .build/stream-report --output .build/stream-summary
python3 -B benchmarks/stream/report.py --output .build/stream-summary
```

The importer reads the original oracle files, CLI hashes, output digests
and DuckDB warm-up profiles. It keeps the process failure separate from
all medians and checks the chosen executable against the saved local
proof and I/O digests. Chart checking is optional for new runs, whose
timings naturally differ from the saved sample.
