# Dynamic width and scan performance

[Engine](../../../engine/table.hex) · [Memory map](../../../engine/MEMORY.md) ·
[Checks](checks.log) · [Interleaved samples](interleaved.csv) · [Commands and SQL](interleaved.log)

## Decision

**No case reached a median 2× gain over DuckDB in the interleaved run.**
The closest was FHV NULL at 1.92×, with one of seven rounds at 2×.
Sparse taxi grouping lost all seven rounds. The full ClickBench scan
won four rounds and grouping won five. Compared with v10, v12 won
six of seven skewed rounds (1.75× paired median) and all seven serial
timestamp rounds (1.08×). The parallel timestamp query lost six of
seven rounds to v10. The queue helps when large files would otherwise
land on the same worker. It does not split a large file inside a list.

In the [matched profiles](profile.log), grouped row processing still
accounts for 60.4% on yellow taxi and 58.1% on ClickBench, close to
60.5% and 58.6% in v10. The single-clause loop removed work, but the
update and group-pointer loops remain. The sampler checks execution
against the matching uninstrumented build. See [v10](v10.pc) and
[v12](v12.pc) for the raw PCs. The earlier [exploratory capture](varied.pc)
helped select candidates.

Getting to 2× on the sparse query would require cutting elapsed time by
roughly 60% at the observed paired ratio. The [separate sparse profile](selectivity/profile.log) attributes 56.0%
of v12 serial samples to row processing, 20.4% to dictionary decoding
and 20.9% to Zstandard. Dense FHV grouping spent 50.7% in row processing.
Serial CPU shares cannot predict parallel wall time, but these measurements
make a row-loop-only fix unlikely to meet the target. Measure bytes
written for decoded values and group pointers before considering a
different execution layout. Keep exact aggregate semantics, original
files and validation. No special cases for benchmark names, constants
or known key ranges belong in the reader.

## What the timings mean

The table shows warm median milliseconds after one discarded warm-up,
with seven measured rounds per query. Each round alternates engine order
relative to the preceding one. We run the same files on Linux ARM64 in
a 3 GiB Docker container on Apple Silicon. The CLI timer for resident
DuckDB 2.0.1 rounds wall time to milliseconds. ZeroLang includes process
startup. Every engine returns the same ordered CSV for each trial.

The ratios are **medians of within-round ratios**. They can differ from
dividing the two median times. Wins count rounds faster than DuckDB.
The final column counts rounds at least twice as fast. Host timing was
variable, so treat individual wins and small differences cautiously.
We also kept the traditional runs with engines timed in separate blocks
for [the original suite](sample/), [additional predicates](varied/) and
[all 100 ClickBench shards](full/). Those runs cover serial and parallel
modes. All 16 earlier query output hashes matched, including projected
controls. Four new queries matched DuckDB as well.

| Case | v10 | v11 | v12 | DuckDB | v10 / v12 | DuckDB / v12 | Wins | ≥2× |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| time | 102.38 | 97.02 | 126.95 | 126.00 | 0.76× | 1.12× | 4/7 | 1/7 |
| fhv | 23.42 | 28.14 | 23.79 | 45.00 | 1.06× | 1.59× | 6/7 | 1/7 |
| null | 32.16 | 27.87 | 23.06 | 44.00 | 1.03× | 1.92× | 6/7 | 1/7 |
| taxi | 67.63 | 66.35 | 71.55 | 77.00 | 0.92× | 1.09× | 5/7 | 0/7 |
| taxigroup | 97.25 | 88.61 | 92.10 | 90.00 | 1.03× | 0.93× | 2/7 | 0/7 |
| hits | 19.80 | 21.95 | 22.01 | 37.00 | 0.97× | 1.66× | 6/7 | 0/7 |
| sparse | 83.19 | 85.69 | 83.12 | 71.00 | 1.00× | 0.81× | 0/7 | 0/7 |
| dense | 24.32 | 25.04 | 25.79 | 44.00 | 0.95× | 1.62× | 7/7 | 0/7 |
| uneven | 28.04 | 28.62 | 28.97 | 33.00 | 1.00× | 1.10× | 7/7 | 0/7 |
| one | 53.39 | 46.61 | 48.23 | 63.00 | 1.11× | 1.31× | 7/7 | 0/7 |
| serialgroup | 415.20 | 418.41 | 420.25 | 418.00 | 0.95× | 0.98× | 2/7 | 0/7 |
| serialtime | 352.91 | 341.75 | 322.85 | 296.00 | 1.08× | 0.92× | 2/7 | 0/7 |
| skew | 149.00 | 151.46 | 94.07 | 120.00 | 1.75× | 1.16× | 4/7 | 1/7 |
| fhvgroup | 27.46 | 30.52 | 31.74 | 39.00 | 0.86× | 1.21× | 5/7 | 0/7 |
| different | 19.95 | 21.20 | 19.19 | 25.00 | 0.80× | 1.21× | 5/7 | 0/7 |
| click | 158.19 | 202.71 | 202.90 | 250.00 | 0.91× | 1.15× | 4/7 | 0/7 |
| clickgroup | 215.62 | 193.75 | 206.16 | 283.00 | 1.02× | 1.40× | 5/7 | 0/7 |

All cases allow eight workers except serialgroup and serialtime. Each
engine uses the same list of paths, including their order.

- **FHV** uses the original 12 NYC 2024 for-hire vehicle files. The
  default selects pickup zones below 100, with drop-off zone as the
  measure. The other cases select missing zones, timestamps from July
  onward or zones ≥10 (dense). The grouped key is the predicate column.
- **Taxi** reads the 12 original yellow taxi files. The default selects
  pickup zones below 100 and sums passenger counts. Sparse selects zone
  132. Uneven uses the first five files and zones ≥200.
- **Hits** groups the first eight ClickBench files by RegionID below
  100 and sums ResolutionWidth. Different reverses those columns and
  selects widths ≥1440. Click and clickgroup use all 100 files, 99,997,497
  rows and the original RegionID predicate. These are custom queries.
- **One and skew** read the same 41,169,720 projected taxi trips with
  integer fares in cents. One uses a single file. Skew places two
  16-million-row files first followed by twelve small files. The old
  scheduler assigned the two largest files to one worker. The projection
  makes this a scheduling control only.

## Implementation decisions

- **v10** is the previous reader. **v11** removes both the 119-field
  ceiling and the 4,032-byte parallel schema limit. It parses extended
  list lengths, checks the count against available footer bytes, allocates
  one descriptor byte per field plus a root byte, and shares the first
  schema across workers. Every later file must match that complete prefix.
  Column count is now resource-bound within the supported flat Parquet
  subset. This does not extend the two selected roles, the supported types
  or the SQL grammar.
- **v12** adds a shared file queue. A single file instead uses an atomic
  next-group counter. A rejected [experiment](../../../experiments/shared-groups.hex)
  also shared groups across small sets of files. Repeatedly walking all
  footers proved expensive. In its [paired trials](paired.csv) median
  FHV zone time rose from 27.07 to 38.43 ms and NULL from 25.31 to 39.47 ms.
  [Whole-file claims](files.csv) removed that penalty in the next comparison.
- The reader copies long Zstandard literal spans a word at a time, with
  an overlapping final word inside the checked span. It loads a single
  grouped comparison's constant and mask once per batch. Both SIMD count
  loops accumulate in two 32-bit lanes and reduce at the tail. The
  16,777,216-row group bound keeps both lanes within range. An early
  tail branch landed one instruction late and failed a 10,000-row INT32
  fixture. The corrected target is now checked at build time.

The [exploratory vector trial](vector.csv) had large swings on the
unchanged control and stopped before the intended skew case. Its two
input layouts had incompatible serialized schemas. The final skew test
rewrites the entire projection with the same writer and verifies row
counts and totals before timing. Only the interleaved run above is used
for the head-to-head conclusions.

## Reproduction

Start with the [project setup](../../../README.md). The full suite uses
the cached [NYC and sample inputs](../real/files.tsv) and [100 input
hashes](../click100/files.tsv). Keep the raw CSV, SQL logs and executable
hashes together. The scaling script writes to a fresh directory.

```sh
benchmarks/public.sh
benchmarks/public.sh varied
benchmarks/public.sh full
benchmarks/scaling.sh full
benchmarks/profile.sh varied
benchmarks/profile.sh selectivity
.venv/bin/python benchmarks/paired_report.py benchmarks/results/scaling/interleaved.csv
```
