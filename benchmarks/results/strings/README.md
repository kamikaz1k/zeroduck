# Byte predicates and the cost of repeated reads

[Reader results](tables.md) · [Storage results](storage.md) · [Tests](validation.log) · [Plan](../../../PLAN.md)

## What changed

The positional reader now accepts `starts_with :http://`, `in :iPad,iPhone`
and `contains :news`. All three operate on bytes. The classifier runs once
per dictionary entry or once per defined PLAIN value. The existing validity
and integer aggregation loops handle the resulting codes. Empty literals
and empty IN members are valid. Commas cannot be escaped inside a list.
Membership checks the list linearly. Substring search checks candidates
one byte apart and can repeat work for long shared prefixes.

The [v14 profile](reader.pc) records 12 serial executions per case on
the first original ClickBench shard. Of 808 samples for URL equality with
the empty string, 742 landed in Snappy tag and copy instructions, including
33 in the existing short backreference path. Only 18 landed in byte
comparison. These are sampled instruction addresses, not cache counters.

A short literal now uses a vector copy when both the input and output
have at least 16 bytes remaining. Only the actual length advances the
cursors. The [memory audit](../../../engine/MEMORY.md) describes the guards.
On identical PLAIN rows the change brought URL equality from 66.99 to
53.70 ms with Snappy. Uncompressed it was 46.35 versus 45.83 ms. On the
original files equality fell from 66.17 to 52.93 ms serially and from
115.70 to 98.55 ms on eight shards. DuckDB took 52 and 76 ms. The
compression change accounts for much of the gain. The remaining parallel
gap needs a fixed-size scaling test.

## Reader comparison

Linux ARM64 container on Apple Silicon, 3 GiB limit, DuckDB 2.0.1.
One worker reads shard 0 and eight workers read shards 0–7. These contain
one and eight million rows respectively. File sets differ between scales.
Each query returns counts, wide sum, extrema and an exact average fraction
for ResolutionWidth. Every timed result is byte-compared. The harness
rotates three engines and discards the first of eight rounds per run.
[One](final-byte1.csv) and [eight](final-byte8.csv) shard runs were
[repeated](repeat-byte1.csv) [separately](repeat-byte8.csv). Tables show
medians of 14 observations and within-round ratios. ZeroLang includes
process startup. DuckDB uses resident CLI query time with millisecond
precision. Existing comparisons use v14 as the baseline. New features
use the first [scalar implementation](../../../experiments/string-scalar.hex).

The original columns are BLOBs. The primary SQL uses BLOB equality and
membership, and decode(URL) for prefix and substring. The latter includes
UTF-8 validation which ZeroLang does not perform. A [separate pass](repeat-byteText.log)
used binary_as_string=true. The same three new filters matched there too.
See the [SQL and hashes](final-byte8.log). The uncompressed and Snappy
controls were rewritten with PyArrow using identical rows, PLAIN encoding,
no statistics and only three columns. Compare those two to each other.

## Is DuckDB storage worth it?

For repeated reads, often yes. The [separate storage trial](storage.csv)
uses DuckDB 2.0.1 on macOS ARM64 in one resident Python connection per size.
Compare within this experiment only. It does not time the Linux reader.
Six columns from the original files were loaded, checkpointed, closed
and reopened read-only. There were no indexes or explicit sorts. Two
controls write those columns into one Parquet file each with 122,880-row
groups. One uses Snappy and one disables compression. Both may still use
dictionary encoding. The original files have many more columns and a
different layout. Timings therefore measure the combined effect of layout,
reader and codec. They do not isolate the file extension.

| Eight million rows | Preparation | Bytes, decimal MB |
|---|---:|---:|
| Original Parquet, selected column chunks only | — | 515.8 |
| DuckDB database | 3.79 s | 703.1 |
| Projected Snappy Parquet | 2.74 s | 472.5 |
| Projected uncompressed Parquet | 2.37 s | 1,443.5 |

The [log](storage.log) shows DICT_FSST on string segments. For nonempty
titles the native table took 39.38 ms versus 83.63 ms on original Parquet
and 46.74 ms on uncompressed projected Parquet. For URL substring search,
native took 122.83 ms versus 156.21 and 131.77 ms. The projected Snappy
file was slightly faster than native on the UTMSource query. For one
million rows the uncompressed projection won several workloads outright.

Each of four arms rotates through all positions over eight measured rounds
after a warmup. All five aggregates must match. The break-even estimate
in [storage.md](storage.md) divides one measured load and checkpoint time
by the median paired saving over original Parquet, rounded up. It assumes
the same data, repeated identical queries and warm caches. Import took
about 85 nonempty-title scans to repay, 109 URL substring searches, or
781 membership queries. The single conversion measurement, OS cache,
source changes and query mix limit generalization. The earlier two-arm
[pilot](pilot.csv) is excluded from those estimates.

**Recommendation.** First benchmark a rebuildable projected Parquet cache
in ZeroLang. Compare its refresh time and size with the savings on actual
queries. If repeated decoding still dominates, test a versioned read-only
column cache. Direct DuckDB compatibility is a larger commitment. Its
[storage documentation](https://duckdb.org/docs/2.0/internals/storage)
describes version-specific formats and compression choices. A reader
would also need catalog and block traversal and an explicit policy for
checkpoint and WAL state. No DuckDB file reader or new storage format was
added here.

Run `benchmarks/strings.sh` with the prepared ClickBench inputs and CLI.
The script generates a fresh results directory and runs each suite once.
