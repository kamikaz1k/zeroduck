# A07 · High-cardinality direct SQL

[Implementation](../../../engine/sql/external/README.md) · [All timings](timings.md) · [Numerical summary](summary.json) · [Previous reader](../adaptive/README.md)

**2 January 2027 UTC.** The default reader can finish exact distinct
counts, grouped distinct counts and text frequencies that exhausted its
tables before. The ordinary 36-query workload changed by 0.1% overall.
The external path is serial and much slower than the other two engines on
large distinct queries.

## What we measured

All inputs were physical local Parquet files in one ARM64 Linux guest.
Each engine ran separately in fresh native processes with the same four
CPU affinity and 5 GiB guest memory ceiling. The machine has eight vCPUs.
DuckDB 2.0.1 used four threads and a 3 GiB setting. Iceblood 0.5.0 used
four workers and `--memory 3072`. ZeroDuck uses fixed internal buffers.
This gives the processes the same machine budget. It does **not** force
all three engines to spill or use the same amount of resident memory.

Parsing, planning, reading, writing CSV and process exit all count.
ZeroDuck binds file arguments to `t`. The other CLIs receive file paths
in SQL. The timings exclude fixture construction, verification, the shell
launcher, interactive sessions and remote access. No R2 requests or writes.
The dashboard's [earlier recordings](../single_node/README.md) have different
CPU counts, scripts, session rules or images.

| Local query, ms | Previous | Automatic | Forced runs | DuckDB | Iceblood |
| --- | ---: | ---: | ---: | ---: | ---: |
| 36 original queries, sum of medians | 6,196.18 | 6,202.40 | — | 18,719.76 | 8,580.45 |
| Distinct signed keys, 1,048,699 | 12.60 | 13.37 | 213.88 | 55.76 | 14.08 |
| Same files, distinct measures by key, top 10 | Refused | 452.10 | 346.91 | 87.78 | 68.23 |
| 68,000,123 signed keys, ordered¹ | Refused | 10,226.08 | 8,971.66 | 1,535.82 | 610.88 |
| Same keys, permuted¹ | Refused | 9,646.57 | 10,270.48 | 1,892.46 | 462.45 |
| 160,001 byte keys, 6,144 bytes each¹ | Refused | 4,209.59 | 3,236.57 | 518.63 | 267.89 |
| Cold startup to first Parquet open | 0.279 | 0.285 | — | 43.841 | 13.279 |
| Cold first answer including exit | 0.740 | 0.744 | — | 49.082 | 18.774 |

¹ One observation per engine with a mathematically known answer. These
three trials establish physical capacity and give rough costs. Each
successful result matched the oracle. The large cases always ran in
previous, automatic, forced, DuckDB, Iceblood order. Page cache and
temperature can affect that ordering. No speed ratios from these single
observations enter the original suite.

For the other rows, validate all eligible engines first and check every
timed result again. Rotate and mirror the execution order. Eight rounds per
original query, eight or ten for the smaller boundary cases, 24 cold starts
on one CPU. For cold starts the executable and 526-byte input were absent
from the guest page cache. Linux libraries, VM and host caches may be warm.
The first clock stops at the first observed input open, even if lazy
initialization continues. The second includes the entire five-row query.

On the 36 original queries the new reader had a lower median than DuckDB
on 36 and Iceblood on 32. Geometric mean speed ratios are 4.91× and 1.83×.
Ratios of summed medians are 3.02× and 1.38×. These are local CLI results
on a restricted SQL subset. The new capacity rows stay out of those ratios.

### Regression review

The earlier guest produced all 36 preflights, 288 trials and the final
completion marker, then the host shell printed an unexpected EOF after
its script changed during the run. [That recording](first.jsonl.gz) stays
visible as a diagnostic. The [clean repeat](archive.jsonl.gz) supplies the
headline. Single-table summed medians decreased by 0.7%, while join
medians in total increased by 3.7%.

We repeated every query with over 7% higher elapsed time than the previous
reader in either pass. [32 balanced rounds](follow.jsonl.gz) per query
brought the largest difference to +2.85% elapsed and +3.07% CPU on
`join-supplier10`. The +18.07% on `report-Q9-100` became −0.14%.
These observations give no guarantee for other machines or workloads.

## Why capacity matters

[61 native cases](oracle.json) compare complete answers against independent
expected rows. The [receipt](check.json) lists every refusal per engine.
The automatic and forced paths both answered 54, the previous build 49,
DuckDB and Iceblood 61. The suite also runs pressure overlays, invalid
budgets, no-replay and no-scratch policies and corrupt tails. In all, 381
native checks include 81 expected denials with no stdout. Twelve separate
CLI argument checks are functional only. A separate Unicorn test runs
240 seeded reductions against a multiset oracle. It verifies exact counts
and accepts any valid byte-key tie at the LIMIT cutoff.

- A collision chain one member beyond 4,096 broke the previous integer
  lookup even though the input had very few rows. The sorted fallback
  has no probe-length assumption.
- 131,073 distinct non-NULL groups plus a NULL group exceed a worker.
  Split the same keys across two files and the workers can fit separately
  but the union can still overflow. Both the top 11 and the unlimited
  answer are checked. Independent controls fill the canonical identity
  map, pair set, byte arena, union and ranking space separately.
- Two independently permuted files contain 2,097,398 rows total. One
  uses Snappy and the other Zstandard. Half of the repeated keys have
  a different measure. Counting keys alone fits. Counting distinct
  measures per group needs a run merge. Applying LIMIT early can change
  which keys win.
- Seven refusals remain in the new matrix. A 1 MiB key succeeds, one
  extra byte fails. Five SQL shapes use a byte-key `IS NULL` predicate
  alone or inside an OR. One scalar distinct predicate uses three
  comparisons. An equivalent range expressed with `BETWEEN` is tested
  separately. These are distinct from support for grouping NULL keys.
- Coverage includes repeated files, empty input, non-UTF8 bytes in hex,
  full signed extrema, quoted strings, NULL-only measures, different
  dictionary assignments, plain and dictionary pages and V1/V2 data.

The large integer inputs use `(i - 34000061) * 1000000007`. The second
file repeats the first 250,003 values. In the permuted case only the
first file's index changes to `i * 42424243 mod 68000123`. The multiplier
is coprime to the row count. The byte case uses eight decimal digits and
6,136 trailing letter z bytes, then repeats 81 keys in a second file.
All three previous-reader attempts refused. The Linux guest removes these
fixtures and their scratch after each run.

## Resources and the next experiment

| Ordered signed case | CPU seconds / elapsed second | Max process RSS, MiB | Local output, MiB |
| --- | ---: | ---: | ---: |
| ZeroDuck, automatic | 1.13 | 803.6 | 520.758 |
| ZeroDuck, forced runs | 0.95 | 104.9 | 520.738 |
| DuckDB | 3.81 | 1,232.9 | 0.004 |
| Iceblood | 3.73 | 639.3 | 0.031 |

Linux `wait4` provides CPU, max RSS and filesystem block charges. RSS
is the largest process, not the simultaneous total for all workers.
Output includes CSV and filesystem writes charged in 512-byte units.
This is separate from device traffic and from the maximum **live**
scratch file lengths. Local output was about 34 MiB for the million-group
case and 943 MiB for wide labels. The 256 MiB default fits neither large
stress workload. Both large integer checks used 1,280 MiB of scratch
allowance, the label check 2,048 MiB. Smaller cases used 256 MiB.

The same 85,056-byte reader runs both modes. Forced runs use
`--max-replays 0 --spill-rows 1048576`, bypassing the failed in-memory
attempt. This can reduce memory substantially but can also cost far more
when an input fits. Even with the first attempt removed, the merge is
serial and neither reference produces comparable disk traffic.

The next experiment should extend the existing [deferred integer partitions](../../../engine/MEMORY.md#deferred-integer-sets)
across the spill boundary. Keep the prefix that fits and write only
excess records. Each reducer must account for both parts of a key before
counting. For grouped distinct, keep each complete group together.
Enforce one shared memory and disk budget and retain the external sort for
skewed or oversized partitions. Check duplicate-heavy, shuffled and long-key controls
at several budgets. With 45–75% of time parallelizable, four cores would
give roughly 1.5–2.3× before coordination costs. That is a sensitivity
estimate for the spill phase. It is not a measured speedup.

### How much data could stay resident?

This is an idealized payload estimate. It excludes framing, block rounding,
extra merge passes and the memory needed for reduction. The proposed strategy
has **not** been timed. The current 64 logs can keep up to 8 MiB each.
For a log with `n` signed values, the smallest excess is
`8 × max(0, n − 1,048,576)` bytes. Ordinary in-memory queries can avoid
these logs entirely.

The 68M trial contains 68,250,126 input values including duplicates.
Applying the reader's partition rule at r10195–r10199 gives 1,063,945 to
1,068,501 values per log. All 64 logs fill. With a 512 MiB resident
allowance this leaves **8.71 MiB** of a 520.71 MiB payload for a first
write. With only 256 MiB resident it leaves 264.71 MiB. At 100 million
evenly distributed input values even 512 MiB leaves 250.94 MiB.
The current sorted path actually charged about 521 MiB on the 68M trial.
Do not extrapolate the small ideal excess to other sizes, types or skew.

## Replay

From the root, no guest needed for the archived checks.

```sh
python3 -B -S benchmarks/single_node/external_report.py
python3 -B -S benchmarks/single_node/test_external_report.py
```

The [offline audit](../../single_node/external_report.py) checks engine
identities, environment, inputs, answers, complete trial order, cold-page
state and the derived tables. [Instruction proofs](proof.json) and
[model checks](model.json) have the narrower scope described in the
[implementation notes](../../../engine/sql/external/README.md#remaining-boundaries).

For a fresh physical run, use the [prepared local guest](../../../workspace/README.md).
The original files, fixture generator, native Linux executables and pinned
Iceblood archive must be available. Keep at least 16 GiB free on the host
and 8 GiB in the guest for the optional pressure runs. Run one at a time.

```sh
bash tests/sql/layout.sh
bash benchmarks/single_node/external.sh check
bash benchmarks/single_node/external.sh capacity
bash benchmarks/single_node/external.sh startup --cycles 3
bash benchmarks/single_node/external.sh archive
bash benchmarks/single_node/external.sh archive --cycles 4 --only MobilePhoneModel top100 report-Q9-100 join-supplier10 join-nation10
bash benchmarks/single_node/external.sh stress
bash benchmarks/single_node/external.sh permuted
bash benchmarks/single_node/external.sh labels
```

The new timings go to stdout. They do not replace the reviewed data.
