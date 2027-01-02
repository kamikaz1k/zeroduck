# How far do the single-node results travel?

**Follow-up on 2 January 2027.** The [sparse join reader](../results/sparse/README.md)
addresses the key-spacing penalty found below. The new regression suite
changes keys, aliases, schema order, shard counts and encodings while
checking complete answers. The observations below describe the previous
`text` reader. The need for new independent data remains.

The [direct reader study](../results/adaptive/README.md) repeats those
controls after enabling local spill and join replay. Forcing different
paths on identical inputs measures how much ZeroDuck gains from its
shortcuts, including dictionary histograms, assigning result groups
during the build and using direct offsets.
It also records where the general and fast paths cost the same and where
overflow makes ZeroDuck slower than DuckDB and Iceblood.

**The recorded gains hold for these specific queries. Generalization remains open.**
I found no evidence that the tested plans require ClickBench field names.
The bigger risks are the workloads chosen, physical layouts and which command
the user runs.

## What survives removing familiar cases?

I replayed the [January 1 recording](../results/single_node/recordings/2027-01-01T224528Z.json.gz)
and checked the answer hashes before regrouping the [timings](../results/single_node/history.json).
These are sums of per-query medians in milliseconds on one Linux ARM64
guest with eight CPUs and 5 GiB. Each `open8` sample timed the second
identical request in a new session, six rounds per engine. The subsets
overlap and were selected after measurement.

| Existing session | Cases | ZeroDuck text | DuckDB 2.0.1 | Iceblood 0.5.0 |
|---|---:|---:|---:|---:|
| Primary scans | 18 | 2,773.2 | 6,688.7 | 3,984.6 |
| Scans excluding five expensive string queries¹ | 13 | 658.0 | 1,625.0 | 938.6 |
| Scans outside ClickBench | 2 | 68.8 | 176.3 | 185.8 |
| Integer joins | 18 | 660.6 | 1,812.4 | 1,084.3 |
| Joins with duplicate dimension keys | 2 | 66.9 | 110.3 | 87.0 |

¹ Removed `phrases100`, `top100`, `google100`, `report-Q14-100` and
`report-Q15-100`. These consume 76% of scan time for each engine, yet the
remaining 13 still run 2.47× faster than DuckDB and 1.43× faster than
Iceblood on aggregate. Iceblood wins four individual scans in the original
set, including `top100` and `users100`.

## Risks to the headline

**High · Data reuse.** ClickBench and its projections account for 16 of
18 [primary scans](../results/sql/archive.tsv) and 97.5%, 97.4% and 95.3%
of scan time respectively. All [14 additional queries](cases.py#L61-L67)
reuse shards 92–99 from that set. They test different SQL on familiar data.
A footer survey of the 201 local inputs matched by name and length found
167 Snappy files, 34 uncompressed and zero Zstandard. Zstandard speed
remains unmeasured here for all three engines.

**High · Join shape.** I checked the eight dimension file hashes and read
their keys. All eight cover contiguous non-NULL integer ranges before
filters. Sixteen of the [18 joins](../sql/joins/cases.tsv) use unique
dimension keys and none returns more than 98 rows. Those layouts favor
[range checks and direct lookups](../../engine/sql/README.md#L132-L149).
The [TPC-H inputs](../sql/joins/tpch.py#L35-L39) project supplier IDs
and integer cents. Eight cases are synthetic. Seventeen use 8–12 fact
files and one uses 100, leaving the [16-file scheduling switch](../../engine/sql/join/buffered.hex#L21-L23)
untested at its boundary in this comparison.

**High · Choice of entry point can reverse the ranking.** In the separate
`entry8` absolute-path control, 18 fresh-process scan medians sum to
2,816 ms for native ZeroDuck, **4,666 ms for the public `./zeroduck` command**,
7,820 ms for DuckDB and 3,757 ms for Iceblood. Publish both ZeroDuck paths.
[Join binding](cases.py#L54-L58) and [session protocols](README.md#what-the-clocks-measure)
also differ. These are end-to-end costs for the stated interfaces.

**Medium · Archive validation.** The [original verifier](https://github.com/kamikaz1k/zeroduck/blob/cf2953cf84046a9f01b8ead7c06041ccfb40f5d8/benchmarks/single_node/audit.py#L88-L102)
accepted separately mutated copies with an invented join SQL hash or
a swapped taxi dimension and updated byte count. Independently rebuilding
the expected SQL fingerprints, ordered inputs and answer hashes from the
case definitions matched **all 51 original entries**. Keep those mutations
as rejection tests. No recorded answer was invalidated.

**Follow-up.** The [new audit](audit.py) and [rejection tests](test_single_node.py)
now enforce those bindings. The [frozen controls and second VM](../results/holdout/README.md)
confirmed the join sensitivity. The most severe loss occurred with specific
regular key patterns. Random sparse keys incurred a smaller penalty.

## Controls before broader claims

- **Binding control passed.** I ran the recorded ZeroDuck binary through
  [PlanMachine](../../tests/sql/machine.py#L23-L30) on paired three-row
  schemas. I changed the paths, renamed fields, reversed column order and
  switched plain Snappy to dictionary Zstandard. All 18 scan plans produced
  identical reader arguments after renaming. This stops before execution.
- **Break the favorable layouts.** Remap both sides and filter bounds with
  `k → 65537k + 17` in signed 64-bit space. Preserve matches and add separate
  cases with skew, NULLs and unequal duplicates. Vary key span around
  131,072 and split identical rows across 15, 16 and 17 uneven files.
- **Reserve an unseen workload.** Freeze SQL, file hashes, engine builds
  and scoring before opening a new source such as sensor telemetry. Vary
  string cardinality, dictionary fallback, codecs and filter selectivity.
  Run all three engines with the same total budget. Verify complete
  answers first, resolve ranking ties explicitly and publish unsupported,
  wrong and unmeasured counts alongside matched timings by workload.
