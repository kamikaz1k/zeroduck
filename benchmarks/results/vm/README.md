# Why DuckDB sped up on the Apple guest

**Use the persistent Apple guest for repeat measurements on this Mac.**
The largest reproducible difference in the string scan is an ARM64 paired
vector load in Snappy decompression. The effect is specific to the two
environments tested. An isolated copy loop reproduces it with just 16 KiB
of input. The cause below the guest instruction level is still open.

[Measurements](tables.md) · [Guest instructions](../../vm/README.md) · [Query definitions](../../runtime_cases.sh) · [Previous four-way study](../runtimes/README.md)

## Replacement target

These are warm medians in ms on the original **99,997,497 ClickBench rows**.
Both engines received all 100 wide shards. Predicate pruning means neither
query needs to read every column or byte. Eight workers, stock DuckDB 2.0.1
and ZeroLang v31. Each cell is **ZeroLang / DuckDB**.

| Query | Docker host mount | Apple host mount | Apple local ext4 |
|---|---:|---:|---:|
| Q37 URL top 10 | 114.49 / 111.56 | 102.27 / 75.50 | 121.06 / 59.54 |
| Q38 Title top 10 | 57.58 / 58.30 | 54.67 / 46.35 | 55.98 / 34.96 |

DuckDB led the Apple-local cases by 2.03× and 1.60×. The [separate restart
check](restart.csv) gave 96.61 / 55.52 and 48.58 / 33.14 ms. The winner
held, the margins varied. Local staging did not improve every ZeroLang
case. Docker had only 8.1 GiB free after staging the controls, so its
original-file measurements use the host mount. Comparing the same
six-column local projections on both guests gave DuckDB 82.71 → 49.45 ms
on Q37 and 41.38 → 31.38 ms on Q38. Keep those timings separate.

## What removed the bottleneck?

1. **Separate query execution from reading Parquet.** For the four-million-row
   single-thread URL count DuckDB took 325.20 ms in Docker and 119.64 ms in
   Apple. After materializing the rows in DuckDB, the same predicate took
   25.55 and 24.77 ms. Materialization is outside the timer and changes the
   physical representation. This localizes much of this gap to the scan.
   The uncompressed URL control still took 137.59 versus 69.02 ms. Some
   overhead survives even without decompression.
2. **Sample the official executable.** The [Docker](control-url.prof) and
   [Apple](apple-url.prof) profiles put 75% and 70% of sampled CPU ticks in
   DuckDB's branchless Snappy decoder. Each profile runs 24 queries and
   compares every answer. Sampling was sparse, so use these shares to locate
   code only. The [release disassembly](apple-release.txt) contains 13
   paired vector loads in that function.
3. **Isolate the instruction.** One ARM64 `ldp q0,q1` reads two adjacent
   16-byte vectors. Repeating these loads over a 16 KiB buffer for a total
   of 128 MiB took 19.04 ms on Docker and 0.89 ms on Apple. Two individual
   `ldr q` instructions reading the same bytes took 0.92 and 0.89 ms.
   All eight vCPUs showed the penalty. Paired 64-bit integer loads were
   within 3%. See [the standalone test](../../vm/core.c).
4. **Change only that operation in an external replay.** Compile
   [DuckDB's tagged Snappy source](https://github.com/duckdb/duckdb/blob/v2.0.1/third_party/snappy/snappy.cc)
   with Debian Clang 14. In its generated char-buffer decoder, [replace 14
   paired loads](../../vm/split.awk) with two loads each, preserving addresses,
   registers and stores. Recompile just this standalone diagnostic. The
   [replay](../../vm/codec.cpp) preloads 1,264 compressed page bodies and
   reuses allocated output. Neither query engine is rebuilt or patched.

| Decode only, ms | Docker stock | Docker split | Apple stock | Apple split | Gap closed |
|---|---:|---:|---:|---:|---:|
| URL | 216.96 | 80.26 | 77.33 | 74.32 | 95.7% |
| Title | 374.27 | 121.83 | 117.97 | 118.12 | 98.6% |
| many | 62.50 | 20.08 | 20.50 | 19.81 | 99.4% |
| spread | 34.48 | 11.45 | 11.52 | 11.22 | 99.0% |

The intervention closed nearly all of the **isolated decoder gap**. That
percentage cannot be applied to end-to-end query time. The external build
uses a different compiler configuration from the release. Each shape ran
stock, split, split, stock with four timed iterations after a warmup per
process. All 32 process outputs matched independent [PyArrow SHA-256
digests](pages.sha256). Both guests produced identical [build and output
hashes](apple-replay.log). The additional shapes use synthetic string keys.

## Other experiments

- **CPU and scheduling.** A single arithmetic chain took 62.61 / 62.41 ms
  (Docker / Apple). Eight concurrent chains took 73.20 / 67.85 ms, or
  73.79 / 68.45 ms pinned. Restricting the entire DuckDB process to one
  vCPU at a time retained the URL disparity. Eight workers incrementing
  one atomic took 367 / 214 ms. Contention can matter on other paths.
  High-cardinality URL grouping still took 150 / 76 ms after materialization.
  Its remaining cost needs separate profiling.
- **Memory and allocation.** A 64 MiB dependent traversal favored Docker
  at 126 / 148 ns per load. Fresh mapping, touching and unmapping 512 MiB
  also favored Docker at 76 / 140 ms. Disabling transparent huge pages for
  the Docker child moved URL time to 304 ms, far from 120 ms. Median
  measured major faults, storage bytes and quota throttling were zero for
  each guest-local DuckDB workload. These are warm reads. CPU time may
  include helper threads and exceed elapsed time.
- **Copying.** Identical libc and test binaries copied large buffers at
  4.95 / 30.73 GB/s. Selecting the existing thunderxt88 libc path in the
  child process lifted that to 25.02 / 29.81 GB/s. The serial raw URL
  query fell to 99.50 ms on Docker. The compressed query still took
  284.10 ms. Changing libc cannot replace loads compiled into DuckDB.
  No global tuning was applied.
- **File access.** For a warm 96.6 MB file, 1 MiB buffered reads took
  19.23 / 8.75 ms and mapped page sampling took 4.32 / 2.69 ms. Both
  checksum one byte per 4 KiB. Only the buffered path copies every byte,
  so this test cannot predict the gain from changing a full scan to mmap.

The guests differ in kernel, virtualization configuration and competing
workloads. This evidence identifies an instruction-sensitive cost. It
does not identify the setting or hardware mechanism behind it, or establish
a DuckDB correctness bug. Retain the release binaries for comparisons.
Use a quiet bare-metal ARM64 host before generalizing the result.

## Measurement protocol

Both guests ran the same Linux ARM64 image, 5 GiB memory request, CPU
mask 0–7, non-root UID and network disabled. See [Apple](apple-env.txt)
and [Docker](control-env.txt). A new ZeroLang process and a resident
DuckDB CLI alternated order. Guest wall time includes result output and
excludes VM startup, staging, correctness comparisons and profiler runs.
The full-data local run had two blocks of seven measured rounds per query.
The host-mounted and default local comparisons used two blocks of five.
The [driver](../../vm/query.sh) checks exact output on every invocation
and enforces canonical Q37 and Q38 hashes. All 764 measured results and
160 warmups matched. The restart check is separate. CSV filenames with
`control` refer to Docker. In [the tables](tables.md), original is local
wide data, mounted is host wide data, default uses local controls including
projected Q37/Q38, small disables transparent huge pages, ram materializes
DuckDB tables, and codecs compares string inputs. The other treatments
select libc paths or constrain vCPU placement.
