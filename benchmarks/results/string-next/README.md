# Fixed-size string reads on ClickBench

[Timings and worker samples](tables.md) · [Validation](validation.log) · [Reproduction](../../string_next.sh) · [Queue](../../../PLAN.md)

## Reader changes

The [literal-only experiment](../../../experiments/byte-literal.hex) replaces
a scalar tail with an exact final vector that may overlap the preceding
copy. The [serial](literal-byteFixed1.csv) and [parallel](literal-byteFixed8.csv)
results were mixed. Empty-URL equality won only four of seven pairs at
each worker count. The shipped [reader](../../../engine/table.hex) also
uses that technique for longer Snappy backreferences at distances of at
least 16 bytes. A store must complete in program order before loading
a later part of the same match. See the [memory audit](../../../engine/MEMORY.md).
The earlier [v15 reader](../../../experiments/byte-v15.hex) is the control.
Both binaries are 19,544 bytes. No new buffers or query syntax are required.

[Boundary tests](../../../tests/string_filters.py) compare full payloads
around multiples of 16 and repeated strings against DuckDB. The writer
chooses the actual Snappy tags. These cases do not guarantee exhaustive
tag coverage. [Static checks](../../../tests/check_strings.py) inspect
the packed branches, loop instructions and displacement guards. The
malformed-file set is a regression check for trusted-input development.
Accepted mutations are not proof of correct decoding.

## Measurements

Use the same eight original ClickBench shards for both worker counts.
The [SQL and hashes](long-byteFixed8.log) identify the inputs. Each trial
compares count, sum, defined count, extrema and the inputs to exact average
as CSV. The Linux ARM64 VM runs a fresh reader process and a resident
DuckDB 2.0.1 CLI with the matching thread setting. The harness rotates all
three arms, drops round zero and reports medians of elapsed times and
separately of paired ratios. The CLI timer has millisecond resolution.
The programs read mounted files without a deliberate cache flush. No cold
read or physical bandwidth claim follows from these numbers.

URL and Title are binary. Equality, inequality and membership use BLOB
comparisons. Prefix and substring SQL use decode(URL), which includes
UTF-8 validation. ZeroLang compares bytes. Consult the [earlier text-mode
control](../strings/tables.md) when interpreting speedups. The prefix
and substring cases are specific to the given literals and hit rates.

## Would a projection help?

[PyArrow](../../../tests/project_strings.py) rewrote the same rows in
the same eight shards and preserved each row-group boundary. It verified
each group after writing. Each projection keeps four columns, allows
dictionary fallback at a 1 MiB target and uses a 1 MiB page target.
Rewriting changes page layout, encoding and metadata as well as schema
width. [Conversion times](projection.log) include reading and writing
once on the host, exclude verification and ran during test activity.
The Linux reader timings include opening the files. The baseline is the
current reader on the originals, the second arm the same reader on the
projection and DuckDB reads that projection. All three must agree.

| Layout | Size in MiB | Host conversion | Empty URL, original → projected | Empty Title, original → projected |
|---|---:|---:|---:|---:|
| Selected original chunks | 458.1 | — | — | — |
| Snappy | 454.4 | 3.70 s | 103.56 → 102.36 ms | 186.34 → 184.35 ms |
| Uncompressed | 1494.6 | 2.67 s | 98.40 → 240.34 ms | 199.29 → 294.23 ms |

Snappy changed little for these equality scans. It won four of seven
URL pairs and three of seven Title pairs. Removing compression increased
the projected size by 3.29× and lost every pair for both scans. Model
membership was an exception, saving about 1 ms on either projection.
That would take thousands of repeated queries to repay a full rewrite.
This VM has a 3 GiB container limit and a mounted filesystem. The data
cannot distinguish cache pressure from transfer cost. Keep the originals
as the default and revisit caching for a specific high-reuse workload.
See the [separate macOS study](../strings/storage.md) for native DuckDB.

## What workers spend time on

The [worker sampler](../../sampler-byte.hex) installs a CPU timer in each
child after fork. The [driver](../../byte_workers.sh) verifies six executions
of each URL filter against ordinary reader output. The [report](../../byte_workers.py)
checks the code against the packed reader and buckets the [sampled PCs](worker.pc).
The main Snappy loops still account for 87.1% of empty URL samples,
84.4% for nonempty and 80.9% for prefix. For substring search the byte
classifier accounts for 52.3% and Snappy 42.5%. These are sampled instruction
locations. They do not identify cache misses or measure wall-time fractions.

The next string experiment should skip noncandidate starts in blocks for
literal substring search. Retain bounded tails, overlapping candidates and
a scalar control. Compare rare and common first bytes, absent literals,
repeated prefixes, short values and arbitrary binary bytes. Keep the
feature queue ahead of further codec specialization.

## Decision

Keep the combined change. [One worker](long-byteFixed1.csv) took 362.88 ms
on URL equality compared with 458.44 previously and DuckDB's 225.
Across [eight workers](long-byteFixed8.csv) and a [repeat](repeat-byteFixed8.csv)
the corresponding medians were 95.84, 106.11 and 78 ms. The new reader won
12 of 14 pairs against v15. On those same rows the reader took 99.25 ms
for the inverse predicate while DuckDB took 168.50 ms. Similar reader
times make sense given the shared decompression work. We did not profile
DuckDB's internals. The serial membership slowdown (42.12 to 49.82 ms)
did not reproduce in a [separate check](check-byteFixedModel.csv), which
went from 41.34 to 40.23 ms. Treat membership as inconclusive. The
eight-worker substring gain was small and won only eight of 14 pairs.
