# Scaling the hash join and grouping by a dimension attribute

[All timings and sampled memory](tables.md) · [Checks](test.log) · [Inputs and SHA-256](files.txt) · [Grouped engine](../../../engine/join-by.hex)

## Findings

On 4,194,304 synthetic fact rows and 131,072 uniformly distributed keys,
the global aggregate took 82 ms with one worker and 97 ms with eight.
DuckDB 2.0.1 took 130 and 44 ms. The parallel crossover appeared by
32,768 keys on this machine. With 256 keys the same eight-worker comparison
took 21 and 38 ms. Treat those points as observations for this data, not
as a general scheduling threshold.

Grouping by a separate dimension attribute at 131,072 keys took 91.56 ms
against 226 ms serially and 92.85 ms against 59 ms with eight workers.
The query returns 97 integer buckets plus NULL. A NULL attribute has a
group. A NULL join key cannot produce an inner-join match. The matching
fact rows get counted once for every selected dimension row, including
duplicates carrying different attributes.

## Locality and merge costs

The VM exposes software and tracing event sources only. Hardware cache
misses, bandwidth and worker placement were not measured. The [host cache
inventory](../cache/host.log) describes Apple Silicon, while [guest
topology](../cache/topology.log) hides physical sharing. The following
checks measure sensitivity to key order and the costs of parallel execution.

* For 131,072 random keys, sorting the same records within each file
  reduced serial time from 82.30 to 70.96 ms for ZeroLang and from
  130 to 110 ms for DuckDB. Eight-worker times fell from 97.08 to 82.08 ms
  and 44 to 42.50 ms. Ordering can also change branch predictability,
  insertion order and merge traversal. These deltas cannot isolate cache misses.
* A 64-byte slot per occupied key gives 16 KiB, 256 KiB, 2 MiB and 8 MiB
  of occupied slots at the four tested cardinalities. Each table reserves
  16 MiB for the main hash region. The dimension hash is shared. The fact
  hashes are private. Each worker can encounter nearly every key, so
  parallelism multiplies private state, copy volume and final merge work.
* Peak sampled proportional set size for the largest random global query
  was 52 MiB serial and 241 MiB parallel for ZeroLang, against 92 and
  134 MiB for DuckDB. These are process memory estimates, not cache occupancy.
  Separate memory runs start fresh processes for both engines and include
  mapped files. Snapshots sum PSS across the reader parent and live workers.
  Short runs can miss peaks or processes. Consult the sample counts in
  [reader](memory.csv), [DuckDB](duck-memory.csv), [grouped reader](grouped-memory.csv)
  and [grouped DuckDB](grouped-duck-memory.csv) logs.
* The [sampler](../../sampler-join.hex) records CPU instruction pointers
  from the parent only, separately from timing. At 131,072 random keys,
  163 of 257 samples landed in the worker merge (instructions 3001–3083).
  The final dimension reduction (4804–4854) accounted for 8.2%. Eight
  executions were checked against the uninstrumented result in each case.
  Worker CPU and time spent sleeping are excluded. The 256-key parallel
  sample is too small for a stable breakdown. [Raw PCs](profile.pc)

The next experiment is to reduce the volume of worker results merged
by the parent. Compare merging directly into output buckets with merging
per-key groups first. Preserve duplicate semantics and the signed sum.

## Method and reproduction

Run `benchmarks/join.sh scale` after installing the test requirements,
ZeroLang packer and Linux ARM64 DuckDB 2.0.1 CLI at `.build/duckdb`.
The [generator](../../../tests/join_scale.py) writes eight equal files
with 524,288 rows each. Each has four equal row groups. Plain values,
disabled compression, no dictionary and omitted statistics limit
encoding and pruning effects. The signed measure is NULL every 31st row.
Dimension keys run from zero through N−1. At the largest size the hot
variant directs 90% of keys to the first 256, and the miss variant draws
from twice the key range. Each engine receives identical bytes.

Both engines run unpinned in a 3 GiB Linux ARM64 Docker VM. The timed
ZeroLang runs include process startup, both scans, aggregation and CSV.
DuckDB uses a resident CLI and its SQL timer. Every result is compared
byte for byte with ordered CSV, including wide sums and exact averages.
One warm-up is discarded per case and engine order reverses each round.
Global results pool 14 rounds across [two](scale.csv) [runs](repeat.csv).
[Grouped timings](grouped.csv) use seven rounds. Times are medians.
Speedups are medians of within-round DuckDB time divided by ZeroLang time.
See [global SQL](scale.log) and [grouped SQL](grouped.log).
