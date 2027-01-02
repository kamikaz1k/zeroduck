# What happens when join IDs stop being consecutive?

Changing both sides of an equality join from consecutive to widely spaced
IDs should preserve every result. It used to change the amount of work
dramatically. Two changes address this in the local SQL reader.

* **Workers now aggregate by what the query returns.** An ID can be hard to
  look up without needing its own running total. When selected keys have
  equal multiplicity, a scalar query keeps just one total per worker. With
  unique keys and a grouped query, a lookup returns the group directly.
  The workers share the read-only dimension table. Unequal multiplicities
  or grouped duplicates still need the per-key fallback.
* **The hash uses the high bits of the ID.** Keys at regular intervals
  could start long searches at the same bucket. The new
  [bucket calculation](../../../engine/sql/join/compact/README.md) spreads
  the starting positions. A match still requires equal full keys. Dense
  intervals and short ranges retain their direct probes.

## Same inputs, four CPUs, fresh native processes

On 2 January 2027 UTC, each engine ran alone in the same 5 GiB Apple Linux
ARM64 guest with CPU affinity 0–3. DuckDB and Iceblood each had a 3 GiB
engine setting. ZeroDuck used its fixed buffers. Each row sums the
per-query medians in milliseconds. Lower is better.

| Workload | ZeroDuck previous (`text`) | ZeroDuck default (`sparse`) | DuckDB 2.0.1 | Iceblood 0.5.0 |
|---|---:|---:|---:|---:|
| 14 wide-key controls | 943.54 | **118.21** | 579.44 | 193.40 |
| 8 narrow-range controls | 52.22 | **51.17** | 340.05 | 94.63 |
| 18 original aggregate joins | 1,070.63 | **1,063.03** | 3,265.74 | 1,505.85 |

[All queries and separate runs](timings.md) · [Summary JSON](summary.json) ·
[Original observation](../holdout/README.md) · [Execution paths](../../../engine/sql/README.md)

The wide-key total is heavily influenced by two strides. Here are individual
scalar queries on 1,048,576 fact rows across 16 files with 65,537 distinct
non-NULL dimension keys. They have the same logical matches.

| Key layout · ms | Previous | Default | DuckDB | Iceblood |
|---|---:|---:|---:|---:|
| Span of 131,072 possible values | 6.37 | 6.26 | 38.44 | 12.41 |
| Span of 131,073 possible values | 28.40 | 7.22 | 38.27 | 11.59 |
| Random | 25.77 | 8.36 | 40.30 | 14.04 |
| Stride 65,537 (`sparse-16`) | 170.94 | 8.53 | 42.41 | 14.95 |

The first two rows straddle the **range** threshold, independent of the
**number of distinct keys** allowed. Just outside the range, both the
[previous](../holdout/spacing/buckets.json) and [current](buckets.json)
hash models take one probe on average. Random IDs also barely change
(1.175 to 1.178). This points to the smaller worker aggregates and merge
as the main gain there. At stride 65,537 the modeled mean falls from
286.785 to 1.178 and the longest search from 1,703 to 11. These are
simulated table searches, separate from the measured query times.
Other keys can still collide.

### Regression checks

The original joins improved 0.7% in total. The biggest percentage slowdown
in that set was 2.8% on `join-small` (0.12 ms). The biggest absolute
increase was 0.62 ms on `join-lineitem` (0.5%). Iceblood still led
`join-lineitem-groups` at 194.56 ms versus 205.14 ms for the new reader,
204.61 ms for the previous reader and 341.36 ms for DuckDB.

The eight narrow controls include dense IDs, a range with holes and dense
IDs shifted by ±2⁴⁶. The dense scalar varied by run. It rose from 6.42 to
7.70 ms in the first run, fell from 6.32 to 6.04 ms in confirmation and
rose from 6.47 to 6.71 ms in a separate 32-round repeat. Across all eight
the repeat sums were 53.28, 52.58, 358.45 and 102.51 ms in table order.
These observations leave room for small regressions on particular inputs.

As a sensitivity check, omit one four-round block from each 12-round run
and pool the 16 remaining samples for every query. Each block is balanced
across engines. Across all nine choices the original joins took 0.3–0.8%
less time, the narrow controls 1.8–3.0% less and wide keys 87.4–87.5% less
than the previous build. These ranges describe this sample only.

The [transformation suite](../../../tests/sql/join_transforms.py) computes
ten logical answers before comparing physical IDs. It covers 180 queries
including shuffled data, skew, signed endpoints, forced collisions, NULLs,
renamed and reordered fields, filters, repeated keys, uneven 1/15/16/17-file
splits and mixed encodings. Both ZeroDuck readers, DuckDB and Iceblood
matched every answer. Four additional scalar and grouped checks used
131,072 and 131,073 distinct non-NULL dimension keys. Everyone returned
the complete result at capacity. Only ZeroDuck refused the larger cases
(exit 2 with empty output). There is no dimension spill in this path.

[Local proofs](../sql-compact/checks/sparse-proof.json) cover 27 selected
instruction properties and reject three intentionally false claims.
The [whole-reader proof](../../../verification/reader/README.md) remains
blocked. Inputs must be trusted.

### Method and replay

The [runner](../../single_node/sparse.py) validates the input digests and
the expected result for each engine before timing. It balances engine
positions and adjacent pairs. Timings include native process startup, SQL,
local Parquet reads and output through exit. File caches were warm after
preflight. No shell wrapper, persistent session, object storage reads or
writes are in this measurement. Cold startup for the new 74,672-byte
reader remains unmeasured. It adds 468 bytes over the 74,204-byte control.

[First](first.jsonl.gz) and [confirmation](confirm.jsonl.gz) each contribute
12 trials per engine per query. The [32-round repeat](repeat.jsonl.gz)
is reported separately. The first host script emitted a shell warning
after the guest had produced the complete end record. We retained all
samples and repeated the full comparison with the script held fixed.
[Replay](../../single_node/sparse_report.py) checks the four image hashes,
schedule, budgets, answer hashes, row counts and completeness of all 4,864
timings and 352 preflights. The fixtures were known during development.
These data do not establish a speedup on unseen datasets or a different host.

```sh
# Offline replay from the project root
.venv/bin/python -B benchmarks/single_node/sparse_report.py
.venv/bin/python -B benchmarks/hosted/buckets.py --sparse
# With the configured guest and verification tools
.venv/bin/python -B workspace/check.py sparse-hash sparse join-transforms single-node
# With the full benchmark inputs
bash benchmarks/single_node/sparse.sh time
bash benchmarks/single_node/sparse.sh repeat
```

See the [guest setup](../../single_node/README.md) for pinned binaries and
data. The offline transformation suite reports Iceblood unmeasured when its
archive is absent. Both timing commands require all engines. Data generation
and validation use Python. The ZeroDuck query engine remains ZeroLang.
