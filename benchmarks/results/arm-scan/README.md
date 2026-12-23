# v32 string scans on Apple Silicon

**Keep the new Snappy loop for BYTE_ARRAY columns.** It adds 428 bytes
to the packed reader, with no extra working buffer. Numeric columns keep
their previous decoder. Retain v31's group table, hash, equality and record
allocation. The persistent Apple VM now runs v32 and retains v31 as a control.

[All paired timings](tables.md) · [Worker samples](profile.md) · [Full groups](groups.csv) · [Validation](validation.log) · [Memory bounds](../../../engine/MEMORY.md#interior-snappy-commands-for-byte-arrays)

## What changed

A Snappy command starts with a tag. The [reader](../../../engine/table.hex)
looks up the output length in a 256-byte table and computes the address
of the next tag independently. Literals and common backward copies share
one vector copy path. Extended literals, four-byte offsets, short distances
and short ends take the existing checked paths. This is hand-authored
ZeroLang on Linux ARM64. DuckDB 2.0.1 stayed unmodified.

All numbers below are warm medians in milliseconds on Apple-local ext4,
eight workers, nine measured rounds in each of two workload orders.
The last column counts paired wins over v31. Medians can disagree with
within-round ratios when the Mac is busy. The [full tables](tables.md)
include the ratios and separate Docker results.

| Workload | v31 | v32 | DuckDB | v32 wins |
|---|---:|---:|---:|---:|
| Title nonempty count, 8 shards | 134.13 | 99.80 | 107.67 | 16/18 |
| URL nonempty count, 8 shards | 56.71 | 50.18 | 48.72 | 17/18 |
| Title count, dense, 4 shards | 53.11 | 43.67 | 42.84 | 16/18 |
| URL count, dense, 4 shards | 36.43 | 32.73 | 33.50 | 13/18 |
| Q37 URL, original 100 shards | 96.54 | 91.82 | 57.58 | 17/18 |
| Q38 Title, original 100 shards | 53.63 | 52.73 | 38.13 | 14/18 |
| Dense URL grouping, 4 shards | 182.08 | 182.53 | 98.66 | 10/18 |
| Low-cardinality synthetic count | 11.02 | 11.32 | 13.93 | 4/18 |

The eight-shard Title and URL scans won all nine Docker pairs against
v31. Docker also reproduced the slight loss on the 1,024-key synthetic
count. Docker used host mounts for the two original queries. Its v32 Q37
lost six of nine pairs to v31. The separate [Apple deployment check](staged.csv)
measured Q37 at 120.86 ms vs DuckDB's 57.25 and Q38 at 52.86 vs 36.84.
Treat the small paired report gains as provisional. DuckDB retains a
substantial lead on the original grouping workloads. The 2× target remains open.

## What the profiles ruled out

- The [v31 worker profile](profile.md) attributed 78% of dense URL count
  samples and 85% of dense Title count samples to Snappy. For dense URL
  grouping, its share fell to 19.5%. Lookup and equality took 30.8%,
  reserving and copying took 16.6%, publication took 9.2% and hashing
  took 11.3%. On 499,604 groups, lookup and equality reached 61.2%.
- On the original Q37 and Q38 inputs, Snappy accounted for 34.5% and
  35.9% of worker samples, with 316 and 131 total observations. Shared
  counter increments were under 1%. These samples exclude parent ranking
  and blocked time. Percentages are approximate. Predicate and mask totals
  count only the listed instruction ranges in the [classifier](../../filtered_report.py).
- The [overlapping key suffix](tail.csv) improved one dense synthetic case
  but lost five of six original Q37 pairs. [Equality alone and early index
  population](lookup.csv) also failed the broader test. Preparing 32 MiB
  of slots helped Q38, but the sparse 1,024-key run went from 7.79 to
  16.76 ms. Leave these changes in experiments.
- The [first tag table](tags.csv) stored both length and advance. Computing
  the [advance directly](advance.csv) helped strings. Applying this to every
  type cost roughly 5% on lineitem in both [Apple](apple-holdout.csv) and
  [Docker](control-holdout.csv) paired comparisons. The final type dispatch
  brought lineitem to 1.00× on Apple and 1.03× on Docker relative to v31.

## Validation and reproduction

All 4,029 timed results and 501 warmups across the experiments matched.
The [driver](../../vm/scan_trials.sh) rotates order, times a fresh reader
process and a resident DuckDB CLI, then compares CSV bytes outside the timer.
All 298,787 Q37 groups and 42,155 Q38 groups matched DuckDB under both
file and row-group scheduling, including every key below the top ten.
The check also matched the stored v31 digests. The release passed 3,102
table cases, 168 stdin checks, nine SQL cases and 612 damage probes.
Some mutations remain valid inputs. All 256 tag values are exercised in
a byte-array payload. Other fixtures cross input and output guard thresholds
and check zero offsets and references before the beginning of output.

From the project root, run `bash benchmarks/table.sh` for regression tests.
With the [persistent guest](../../vm/README.md), Docker and the existing
holdout fixtures available, `bash benchmarks/vm/scan.sh` runs the profile,
full-group check and selected three-way timings in a fresh directory.
Use `.venv/bin/python benchmarks/vm/scan_report.py` for the saved results.
The study uses the staged ClickBench data, yellow taxi projection, narrow
hits, eight projected Snappy files and SF10 balanced lineitem. Additional
holdouts occupy about 829 MiB per guest during the comparison.

Next profile the parent ranking and worker service times separately on v32.
Measure group cardinality and lookup locality before changing the table.
Compare every group under both schedules for each viable candidate.
