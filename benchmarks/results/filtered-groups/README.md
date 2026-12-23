# Filtered byte grouping on Linux ARM64

[Paired results](tables.md) · [Worker profiles before](profile.md) and [after](after.md) · [Exact outputs](groups.csv) · [Validation](validation.log) · [Memory map](../../../engine/MEMORY.md#combining-frequent-byte-keys)

## Release results

| Query | Current | v29 | DuckDB 2.0.1 | Paired gain over v29 |
|---|---:|---:|---:|---:|
| Q37 URL | 112.25 ms | 117.48 ms | 103.14 ms | 1.04× |
| Q38 Title | 59.45 ms | 61.07 ms | 57.41 ms | 1.02× |

These reports are close to DuckDB. Both still trail it. Use the matched
v29 reruns to judge progress because absolute times varied across sessions.
File scheduling beat row-group scheduling on both reports. The latter
took 152.44 and 115.02 ms and repeated footer work across workers.

The largest gains came when many rows passed and keys repeated. At 90%
selection with file scheduling the hot, spread and dictionary cases
improved 3.02×, 1.84× and 3.64× over v29 on paired medians. Against
DuckDB those ratios were 1.41×, 1.48× and 1.72×. At 10% selection the
hot and spread cases lost 2% and 5% to v29. With 499,604 groups the
reader took 134.60 ms versus DuckDB's 74.42 ms. Q11 and Q14 grouped
distinct controls also remained slower than DuckDB.

### Measurement

[The first run](release.csv) and [rerun](rerun/release.csv) each include
three report sessions, recorded in release, repeat and third CSV files.
The harness drops one warmup per session and keeps the next seven triples,
for 42 pairs per report and 14 per other case across the two runs. Each
triple rotates the current reader, v29 and DuckDB. The [summary script](../../filtered_tables.py)
pools the individual latencies and separately takes the median of
within-round ratios. The two ratios can differ from ratios of medians.
The harness labels the new reader `join` and v29 `baseline`. These
are single-table queries. No outliers were removed.

Each reader launches a fresh Linux ARM64 process against a resident
DuckDB CLI with eight threads. Measurements include opening files,
execution and writing output in the container. Comparison, packing and
Docker startup stay outside the timer. All three run under the same
5 GiB memory limit with swap disabled and read-only inputs. The runner
checks exact keys and counts each round. The [release validation](validation.log)
passed 2,933 table cases, 399 floating-point cases, 168 stdin checks,
nine SQL checks and 612 damage probes with no unexpected outcomes.
The input contract still requires trusted files.

## Where the time goes

Q37 and Q38 have five filters, a byte grouping key and a top-ten ranking.
They exercise comparatively little contention between workers. Only four
of 325 row groups can contain the requested counter. The full reports
still read 100 original files. Data-page work depends on the surviving
row groups.

| Workload | Worker samples in shared increments before | After |
|---|---:|---:|
| Q37 URL | 2.3% | 1.9% |
| Q38 Title | 3.0% | 1.2% |
| Hot key, 90% selected | 64.8% | 4.0% |
| Spread, 90% selected | 52.7% | 6.6% |
| Dictionary, 90% selected | 81.8% | 24.0% |
| Many keys, 90% selected | 11.9% | 10.3% |

The [profiling runs](../../filtered_profile.sh) collect worker instruction
addresses from eight executions of each shape. Both sampler binaries
request a 500 μs SIGPROF interval. [The report](../../filtered_report.py)
checks the hook and compares each instrumented body to its original.
Every run matched the corresponding unsampled output. Shares refer to
worker CPU samples. They exclude parent ranking, blocked time and time
outside the process. They include successful updates as well as retries.
Sample totals vary, particularly for short dictionary reads.

After the changes, Snappy accounts for 30.4% of Q37 and 26.6% of Q38
samples. Lookup and equality take 17–18% on these reports and 57% on
the dense many-key control. Future experiments should separate string
access from decompression before changing either loop.

## Implementation and controls

1. **Combine masked counts locally.** On pages of at least 8,192 logical
   rows each worker uses an existing 128 KiB scratch area to hold 8,192
   counter addresses and counts. Full pointer comparison protects against
   collisions. Conflicts go straight to the shared counter. At page end the
   worker adds each resident count once. The previous reader already did
   this for unfiltered byte frequencies. NULL and empty remain separate.
   See [matched controls](cache.csv) and [page views](cache-reports.csv).
2. **Reduce record padding.** Each record contains a 20-byte header and
   the key. Allocate the larger of 64 bytes and that size rounded up to
   eight bytes. Previously the reader added 64 bytes to every key before
   rounding. The 64-byte minimum preserves the slot capacity argument.
   Both allocation paths, the parent scan, padding records and partition
   copies use the same stride. See [synthetic](stride.csv), [page views](stride-reports.csv)
   and [wider filters](stride-hits.csv) against the counter-only reader.

| Live keys | Original MiB | Current MiB | Reduction |
|---|---:|---:|---:|
| Q37 | 55.17 | 42.67 | 22.7% |
| Q38 | 5.78 | 4.04 | 30.0% |
| Many keys, 90% selected | 38.12 | 30.49 | 20.0% |

[These sizes](groups.csv) are computed from the actual bytes of every
output key. They exclude unused dictionary entries, abandoned concurrent
reservations, page rounding, hash slots and worker scratch. They measure
the live record layout only. The reserved virtual address ranges are unchanged.

## Rejected experiments

- A [second multiply and shift](mix.csv) dispersed numbered key tails.
  It improved the dense many-key test by 1.13× but lost 4–7% on several
  other controls.
- A [smaller first probe range](compact-reports.csv) reduced initial
  slot coverage from 32 MiB to 8 MiB, preserving the original overflow
  address. Q38 improved 1.30×. Both [many-key cases](compact.csv)
  regressed, with paired ratios of 0.83× and 0.87×.
- [Combining both changes](both-reports.csv) helped Q38 and recovered
  some [synthetic losses](both.csv). With [broader real filters](both-hits.csv),
  it lost on both high-cardinality cases. These controls use the first
  four ClickBench files with IsRefresh set to zero or one. The two
  predicates give roughly 798,470 vs 64,190 Title groups and 1,502,651
  vs 124,345 URL groups after excluding empty strings. Several runs
  had large timing spikes. The release keeps the original probe layout.

## Reproduction

Run `bash benchmarks/filtered_groups.sh all` from the project directory
with the local ZeroLang packer, Python environment, Linux ARM64 DuckDB
2.0.1 CLI, Docker image and original 100 ClickBench shards. The
[driver](../../filtered_groups.sh) accepts `profile`, `checks`, `stages`
and `timings` separately. The [fixture generator](../../filtered_data.py)
writes eight 500,000-row shards with identical selection gates. Each
shape uses 12-byte keys. Hot assigns about 90% to one key. Spread and
dictionary use identical values across 1,024 possible keys. Many
uses 500,000 possible keys. The common gate selects roughly 10% or 90%.
Tests rank one winner on these inputs, with the complete results verified
separately. File scheduling hands out shards. Row-group scheduling
assigns row groups across all shards and rereads each footer per worker.

The [full comparison](../../filtered_check.sh) sorts and compares every
key and count with DuckDB for all ten shapes under both schedules.
[Layout checks](../../../tests/check_filtered.py) cover every permitted
length and padding size. The [capacity check](capacity.log) requires an
oversized one-pass read to fail with status 2 and no output, then
compares a successful adaptive fallback with the previous diagnostic
reader. The [capacity trace](capacity.csv) is from that diagnostic
control, which retains the previous record size.
