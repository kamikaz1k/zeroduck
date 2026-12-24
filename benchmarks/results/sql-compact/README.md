# Sharing Parquet routines between the two scans

[Dashboard](../../../PROGRESS.html#compact) · [First campaign](pairs/) · [Second campaign](pairs-repeat/) · [Direct joins](direct/) · [Checked summary](summary.json) · [Audit code](../../sql/joins/compact.py)

24 December 2026 · Linux ARM64 · Local Parquet

**The default SQL and REPL executable is 74,204 bytes, down 8,372
bytes (10.14%).** Joins now add 17,196 bytes over the 57,008-byte SQL
reader. That is a 32.7% reduction in the cost of adding joins. The
practical win is smaller code. We saw no consistent speed change across
the three matched 18-join comparisons.

## Direct comparisons against DuckDB 2.0.1

| Workload | Timed pairs | ZeroDuck ms | DuckDB ms | Summed | Geometric | Faster | At least 2× |
|---|---:|---:|---:|---:|---:|---:|---:|
| [18 primary SQL queries](../sql/archive.tsv) | 576 | 5,144.13 | 10,399.41 | **2.02×** | 2.55× | 18/18 | 11/18 |
| [14 additional queries](../../sql/other.tsv) | 448 | 1,454.46 | 2,214.78 | **1.52×** | 1.81× | 13/14 | 4/14 |
| [18 aggregate joins](../../sql/joins/cases.tsv) | 432 | 771.46 | 1,904.94 | **2.47×** | 2.71× | 18/18 | 14/18 |

The same Apple Silicon Mac ran all three comparisons in a persistent
Linux ARM64 guest with eight vCPUs and 5 GiB of RAM. Each engine
received the same SQL text. For single-table statements that text
includes the Parquet paths. Joins name `t` and `d`. DuckDB created
temporary views for these names before timing. ZeroDuck received
their paths as arguments. The measurement starts with a fresh
ZeroDuck process or a command sent to a resident DuckDB CLI. It
includes parsing, binding and planning the SELECT, executing it and
writing CSV. The guest uses a monotonic clock. Every answer is
checked after timing. Warmups are excluded.

We alternated which engine went first. Both forward and reverse
statement orders ran eight pairs per single-table query in each of
two campaigns, giving 32 pairs per query. The joins ran 12 pairs
in each direction, giving 24 per query. Summed speedup divides the
sum of DuckDB's per-query medians by the corresponding ZeroDuck total.
Geometric mean, faster and at least 2× use the median **paired**
speedup of each query. The ratio of two medians can differ from the
median of ratios.

### How sensitive are the single-table results?

| Workload | First direct campaign | Repeat | Pool then take medians | Medians within each run | Raw total | Full-list median |
|---|---:|---:|---:|---:|---:|---:|
| Primary 18 | 2.41× | 1.92× | 2.02× | 1.83× | 1.87× | 1.93× |
| Additional 14 | 1.68× | 1.22× | 1.52× | 1.48× | 1.24× | 1.81× |

The first two columns pool the two directions of that campaign. The
headline pools all four runs by query. The next column takes medians
**within** each run and adds those time columns before dividing. The raw
total simply adds all timed calls. The final column measures a different
schedule. Each engine runs the entire list before switching. There are
six passes in each direction per campaign, or 24 per workload.

The primary workload shows why the distinction matters. Forward and
reverse came to 1.86× and 2.05× the first time, yet pooling those times
before taking medians gave 2.41×. A median of combined samples need not
equal an average of their medians. Changes in the two engines' medians
also have different weights across queries. We scheduled one full
repeat after seeing this discrepancy and retained every complete pass.
The repeat measured 1.58× forward and 1.93× reverse. The pooled result
of **2.02×** is sensitive to order. It was **2.30×** with ZeroDuck
first in each pair and **1.88×** with DuckDB first.

One expensive URL substring scan, ClickBench Q21, accounts for 58.5%
of the gap in the summed medians (883 ms against 3,958 ms). Dropping
its observed times gives **1.51×** for the remaining 17. This
calculation holds all the other times fixed. Actually skipping the scan
could change page residency. The join result is less sensitive to
removing the eight short synthetic probes, moving from **2.47×**
to **2.39×** across the ten longer statements.

The full primary lists had medians of 1.62× and 2.40× across the two
campaigns, giving 1.93× overall. ZeroDuck won 23 of 24 passes and
cleared 2× in ten. During these lists the one-minute host load ranged
from 68 to 754 on ten CPUs. The host swapped 18.3 GiB in and 19.1 GiB
out during the first set and 25.9 GiB in and 27.1 GiB out during the
second. These counters cover the entire host. They cannot tell us
which query or application caused the traffic. The direct join run
saw loads of 37–43 and much less swapping. Comparing timings across
runs directly would conflate the reader change with these conditions.

On the separate 14 statements, 13 had paired medians above parity.
The exception was grouping by OS and browser minor version, at 0.97×.
Shared won 15 of its 32 pairs. Its individual median was 35.12 ms and
DuckDB's was 42.55 ms, illustrating why independent timing medians
can suggest a different winner. On this set Shared won 22 of the 24
full passes and reached 2× in 11. The full-list range was 0.54×–5.87×,
compared with 0.83×–5.31× on the primary set.

## What actually disappeared

| [Reader selection](../../../engine/sql/README.md#implementation-and-checks) | File | Added by joins | Saved vs. Buffered |
|---|---:|---:|---:|
| [Buffered](../sql-promotion/README.md), previous default | 82,576 B | 25,568 B | — |
| Decoder, only Zstandard shared | 78,404 B | 21,396 B | 4,172 B |
| Shared, new default | **74,204 B** | **17,196 B** | **8,372 B** |

On a typical compressed page the join worker now calls the existing
dispatcher at file offset 5,152 instead of the copy at 66,080. The
dispatcher saves the same return register in the worker's frame. After
decoding, the worker resumes its join. The two paths can share code
without sharing their buffers. See the [call and return example](../../../engine/sql/join/compact/README.md#one-concrete-call).

The earlier join build included a second copy of five Zstandard regions.
Together they account for 4,172 bytes, even though the code between
them includes join-specific checks. The smaller of the two new builds
also shares compact-integer parsing, metadata and name handling, parts
of formatting, Snappy dispatch and constants. The 4,096-byte planner
remains, followed by 13,100 bytes for the join kernel.

[Comparing the packed control flows](../../../tests/sql/compact_layout.py)
gives this disjoint accounting for Shared. The five Zstandard regions
already contribute to these categories.

| Removed from the old join kernel | Four-byte positions | Bytes |
|---|---:|---:|
| Reachable operations with identical words in the scan reader | 1,009 | 4,036 |
| Unconditional forwarding branches and no-ops | 168 | 672 |
| Duplicate literals and tables | 133 | 532 |
| Other positions unreachable from the join entries, including padding | 783 | 3,132 |
| Total | **2,093** | **8,372** |

Removing 2,093 positions does **not** save 2,093 instructions per query.
A worker still executes the decoder when it encounters compressed data.
The two scans retain separate frames, worker control flow, aggregation
state and output paths. Their scratch limits are unchanged. Further
repacking of the single-table reader to reach a round size target
would move unrelated code. We stopped here.

The [source files](../../../engine/sql/join/compact/README.md) supply
all replacement words and lengths directly. The build copies source
words in order. It never computes branch encodings or generates SQL.
The [size history](../sizes/README.md) compares the final image with
the 75,508,568-byte DuckDB CLI. The ratio is 1,018× by file length and
768× by file bytes in load segments. The CLI supports many more
operations. Neither metric measures runtime memory use.

## Did sharing slow anything down?

These trials rotated both readers and DuckDB together. Each line pools
forward and reverse query order before taking medians. Times are sums of
per-query medians in milliseconds. The change is the candidate elapsed
time divided by Buffered time, minus one. Negative means faster. Rows
from the same four-engine trial share their two controls. Three-engine
comparisons use all six launch orders. The four-engine run uses twelve
orders to balance each engine's position and which engine preceded it.

| Workload and raw calls | Buffered | Candidate | DuckDB | Change | DuckDB ÷ candidate |
|---|---:|---:|---:|---:|---:|
| [Identical copies](identical/), 18 joins | 932 | 957 | 2,710 | +2.6% | 2.83× |
| [Decoder in four-way trial](balanced/), 18 joins | 774 | 782 | 2,050 | +1.0% | 2.62× |
| [Shared in four-way trial](balanced/), 18 joins | 774 | 784 | 2,050 | +1.3% | 2.61× |
| [Shared repeat](repeat/), 18 joins | 762 | 748 | 1,902 | −1.9% | 2.54× |
| [Shared, swapped launch names](swapped/), 18 joins | 947 | 949 | 2,334 | +0.2% | 2.46× |
| [Extra joins](holdout/), 12 dense and gapped cases | 1,654 | 1,562 | 3,906 | −5.6% | 2.50× |
| [Primary 18](single/), single table | 3,316 | 3,253 | 6,792 | −1.9% | 2.09× |
| [Additional 14](single/), single table | 769 | 769 | 1,328 | −0.1% | 1.73× |

**Interpret the small changes cautiously.** Two copies of the exact
same executable split wins 9–9 while their sums differed by 2.6%.
This gives one example of the noise, without establishing a confidence
interval. Removing just the ClickBench join reverses the direction of
both the four-engine result and the first repeat. The single-table
reader and frontend stayed byte-identical at their original addresses.
Only the two segment length fields changed before byte 57,008.

The 12 additional joins include large outputs and dimension key gaps.
The paired geometric mean over Buffered was 1.01×. On the one large
supplier key query with a gap, the medians were 375 vs. 500 ms, while
the median of the paired time ratios was 0.99×. That query alone
accounts for more than the total difference. The [first run](holdout-busy/)
also passed, at 2.59× DuckDB, with an ARM emulator active on the host.
We kept it separate and repeated with the emulator idle. The host was
still busy, reaching a one-minute load of 79.5 on 10 CPUs. The attached
host logs record machine-wide load and swap, without attributing them
to either engine.

### Trials excluded from the headline

- A [first shared trial](first/) took 4.8% longer than Buffered. One
  supplier query took 162 vs. 114 ms. In the four-engine trial that
  query took 122 vs. 122 ms. The earlier image failed the stricter
  error-path check below and was superseded.
- [Decoder by itself](only-decoder/) took 13.6% longer overall. It was
  6.0% faster in forward order and 20.5% slower in reverse. The 12-order
  four-way trial put its summed time within 1% of Buffered.
- The [interrupted run](interrupted/) ended with an unexpected EOF
  after a change to a live-mounted shell script. Both directions were
  excluded. The runner now stages a private script copy before timing.

### Did any individual join get slower?

Shared won **668 of 1,296** matched calls against Buffered. The median
paired change in time was −0.49%. That small overall difference can
hide losses. For example, grouping lineitem took 3.8 ms longer in two
trials and 7.8 ms less in the swapped trial. The 131,072-key random
grouping query took about 0.4 ms longer in each trial. In matched pairs
it was 0.09 ms faster in forward order and 1.73 ms slower in reverse.
The duplicate-key taxi query and the half-miss scalar query also lost
time in all three trials. We cannot rule out small per-query regressions.

The first three columns are differences between query medians in ms
(Shared minus Buffered). The next three columns use 72 matched pairs
per statement across the three trials. Paired ms and % give medians of
time differences and relative changes. The last column uses the same
percentage calculation for 12 pairs of **identical** Buffered copies.
Positive values indicate a slower first build. The swapped trial
reverses the executable names and we restore the comparison direction.

| Join | Four engines | Repeat | Swapped | Shared wins | Paired ms | Paired % | Identical % |
|---|---:|---:|---:|---:|---:|---:|---:|
| Taxi · unique keys | +0.90 | −0.41 | −1.85 | 41/72 | −0.35 | −1.4% | +3.7% |
| Taxi · duplicate keys | +0.78 | +0.94 | +1.07 | 33/72 | +0.37 | +1.0% | +1.7% |
| Taxi · duplicate keys by group | −5.88 | +1.01 | +2.52 | 37/72 | −0.52 | −1.5% | +5.8% |
| Lineitem · filtered | +4.91 | −0.37 | +2.53 | 33/72 | +0.86 | +0.9% | +1.1% |
| Lineitem · by group | +3.83 | +3.82 | −7.77 | 31/72 | +5.29 | +4.0% | −0.3% |
| ClickBench · 100 shards | +12.53 | −19.30 | −1.11 | 34/72 | +0.36 | +0.4% | +0.8% |
| TPC-H · 10k suppliers | +0.87 | −1.53 | +1.42 | 43/72 | −0.25 | −2.4% | +2.2% |
| TPC-H · 10k by nation | +0.44 | +0.14 | −0.75 | 28/72 | +0.40 | +3.9% | −6.2% |
| TPC-H · 100k suppliers | −0.26 | +3.49 | −6.44 | 41/72 | −1.89 | −1.4% | −12.9% |
| TPC-H · 100k by nation | −3.92 | −0.70 | +14.86 | 37/72 | −0.25 | −0.2% | −9.3% |
| 256 keys · random | −1.64 | −0.40 | −0.01 | 49/72 | −0.47 | −9.0% | −1.3% |
| 256 keys · random by group | +0.21 | +0.21 | −0.08 | 33/72 | +0.27 | +6.1% | −35.1% |
| 131,072 keys · random | −1.62 | −0.42 | −1.49 | 51/72 | −0.62 | −7.8% | −14.9% |
| 131,072 keys · random by group | +0.47 | +0.40 | +0.44 | 31/72 | +0.38 | +4.0% | +11.3% |
| 131,072 keys · sorted | +0.88 | −0.74 | −1.18 | 40/72 | −0.25 | −3.6% | −1.4% |
| 131,072 keys · sorted by group | +0.04 | −0.91 | −0.53 | 37/72 | −0.05 | −0.5% | +6.8% |
| 131,072 keys · half miss | +1.45 | +0.10 | +1.49 | 35/72 | +0.39 | +5.2% | +4.0% |
| 131,072 keys · half miss by group | −3.88 | +0.34 | −1.38 | 34/72 | +0.22 | +1.3% | −3.8% |

### How much code runs?

The [worker replay](../../../tests/sql/check_shared_trace.py) checked
the actual ordered ARM64 instruction addresses on 15 fixed examples
from SQL entry through binding, dimension build and one child worker.
It includes cutoffs, compound predicates, missing keys, duplicate build
keys and grouping by an attribute. These are small controlled examples.
The emulator does not run all workers, merge their results or time the CPU.

| [Dispatches across 15 cases](checks/paths.json) | Buffered | Decoder | Shared |
|---|---:|---:|---:|
| All instructions | 1,065,532 | 1,065,532 | 1,060,193 |
| Excluding direct unconditional jumps and no-ops | 1,002,870 | 1,002,870 | 1,002,870 |

Normalizing the instruction locations to their original source positions
let us compare **each ordered path**, including actual call returns.
The non-forwarding paths and syscall sequences matched exactly for
each case. Shared saved 5,339 dispatches (0.50%). Decoder alone saved
zero in these examples. The file reduction primarily eliminates
duplicate copies of code. It predicts little about elapsed time.

## Checks and limits

The default image has SHA-256
`16aedd848f3efb77f071e56a34ada2ffb1bb60ad0cce89edafd17b5c09897a63`.
The [build gate](checks/layout.log) verifies both packed images against
the frozen buffered executable. It follows 3,892 pairs of control-flow
locations per layout. It checks both arms of each conditional, calls
and their continuations, return instructions and the contents of
referenced literal pools. It skips only direct forwarding branches and
no-ops. All 12 negative controls failed as intended.

**A real difference on errors.** The old kernel rejected at its own exit.
A failure inside a shared helper can wait for outstanding children before
exiting with status 2. The join-only required-page check at source word
`k3763` must still go to `k73`. The first candidate incorrectly redirected
it into common cleanup. We restored the local branch and now test the
earlier bytes as a negative control. The checks cover all 74 edges to
common cleanup in Shared and 59 in Decoder. These are checks under the
existing calling convention, not a proof of every return address, worker
schedule or failure mode.

| Validation per compact build | Outcome |
|---|---|
| Five single-table seeds | 1,180 DuckDB matches, 260 expected rejections |
| Three join seeds | 1,200 joins and three controls matched DuckDB, six large counts checked separately, 261 expected rejections |
| [Zstandard and footer cases](checks/shared-codec.json) | 12 matches, 72 damaged inputs rejected with status 2 and no rows, also checked on Buffered |
| [Snappy, scheduling and output](checks/shared-profile.log) | 520 valid blocks, 216 invalid blocks, both schedules, short writes, limits and complete CSV rows |
| [Plan and page checks](checks/shared-plans.log) | 800-term predicates, exact distinct, NULLs and a million-row ClickBench shard |
| [ARM64 worker models](checks/shared-trace.log) | 2,360 builds, 12,240 pages, 144 general probes and 15 SQL-to-worker traces |
| [SQL capability checks](checks/shared-capabilities.json) | All 40 statements preserved expected support, answers and rejections |

The new default also reproduced all [72 single-table](checks/shared-cli.log)
and [60 join](checks/shared-join-cli.log) checks through the one-shot
command and the REPL. A [clean demo](checks/demo.log) rebuilt all four
readers from empty caches and joined three pinned GitHub blobs offline.
[All logs](checks/) carry the details.

The [24 existing join claims](checks/shared-proof.json) and [three
buffering claims](checks/shared-buffer.json) were rerun on both layouts.
The audit checks the original instructions and specifications at their
actual new file offsets. Z3 and Bitwuzla agreed on all 67 conditions.
The first 24 claims also have 2,063 ARM64 emulations and three deliberately
false controls. One [negative control timed out](checks/shared-timeout.json)
before an [unchanged retry refuted it](checks/shared-refutation.json).
Seven earlier SQL proof fragments are byte-identical. Whole-reader
verification still stops at byte 976, where ZeroLang treats inline data
as code. Use trusted files. See the [exact scope](../../../verification/README.md#sql-inner-joins).

## Reproduce

From the repository root, `python3 -B benchmarks/sql/joins/compact.py`
rechecks the saved measurements without running either engine. It checks
reader and DuckDB identities, statement and result hashes, schedules,
warmups, complete forward and reverse inputs and the stored summary.
See the [benchmark environment](../../sql/README.md) and
[proof setup](../../../verification/README.md) for fresh runs.

```sh
bash tests/sql/layout.sh --stages
.venv/bin/python -B tests/sql/check_shared_trace.py --out .build/paths.json
.venv/bin/python -B tests/check_repl.py
for variant in shared decoder; do
  reader=.build/zeroduck-$variant
  for seed in 918284 295017 44709 778991 1288339; do
    .venv/bin/python -B tests/sql/check_queries.py --apple --reader "$reader" --seed "$seed"
  done
  for seed in 93811 271828 514422; do
    .venv/bin/python -B tests/sql/check_joins.py --apple --reader "$reader" --seed "$seed"
  done
  .venv/bin/python -B tests/sql/check_join_codec.py --apple --reader "$reader"
  .venv/bin/python -B tests/sql/check_plans.py --real --reader "$reader"
  .venv/bin/python -B tests/sql/check_capabilities.py --apple --reader "$variant"
done
bash benchmarks/sql/check_cli.sh
bash benchmarks/sql/check_cli.sh --joins
```

Use the existing Apple guest with its 140 verified Parquet inputs and
the 60 [join fixtures](../../sql/joins/fixtures.py). Run one timed job
at a time. These commands create new output directories.

```sh
out=$(mktemp -d .build/compact.XXXXXXXX)
run=benchmarks/sql/joins/run.sh
shared=.build/zeroduck-shared
old=.build/zeroduck-joins
decoder=.build/zeroduck-decoder
SQL_READER=$old HASH_READER=$old bash "$run" "$out/identical" 6
SQL_READER=$decoder HASH_READER=$old bash "$run" "$out/only-decoder" 6
SQL_READER=$shared HASH_READER=$old DECODER_READER=$decoder bash "$run" "$out/balanced" 12
SQL_READER=$shared HASH_READER=$old bash "$run" "$out/repeat" 12
SQL_READER=$old HASH_READER=$shared bash "$run" "$out/swapped" 12
SQL_READER=$shared HASH_READER=$old bash "$run" "$out/holdout" 6 holdout
SQL_READER=$shared bash "$run" "$out/direct" 12
bash benchmarks/sql/joins/control.sh --compact-control "$out/single"
bash benchmarks/sql/joins/control.sh --compact-direct "$out/pairs"
bash benchmarks/sql/joins/control.sh --compact-direct "$out/pairs-repeat"
```

## All 18 joins against DuckDB

Times are medians in milliseconds from the separate [two-engine run](direct/).
Paired shows the median of the within-pair DuckDB-to-ZeroDuck time
ratios. Wins are individual pairs.

| Join | ZeroDuck ms | DuckDB ms | Paired | ZeroDuck wins |
|---|---:|---:|---:|---:|
| Taxi · unique keys | 30.30 | 48.09 | 1.645× | 23/24 |
| Taxi · duplicate keys | 43.41 | 60.09 | 1.468× | 23/24 |
| Taxi · duplicate keys by group | 38.34 | 71.98 | 1.837× | 24/24 |
| Lineitem · filtered | 74.36 | 173.78 | 2.251× | 24/24 |
| Lineitem · by group | 142.99 | 253.98 | 1.598× | 23/24 |
| ClickBench · 100 shards | 87.99 | 255.23 | 2.684× | 24/24 |
| TPC-H · 10k suppliers | 10.35 | 21.74 | 2.132× | 24/24 |
| TPC-H · 10k by nation | 11.70 | 31.14 | 2.760× | 24/24 |
| TPC-H · 100k suppliers | 141.68 | 397.24 | 2.757× | 24/24 |
| TPC-H · 100k by nation | 129.03 | 385.66 | 3.276× | 24/24 |
| 256 keys · random | 3.63 | 17.53 | 5.103× | 24/24 |
| 256 keys · random by group | 3.97 | 18.47 | 5.034× | 24/24 |
| 131,072 keys · random | 7.22 | 27.72 | 3.697× | 24/24 |
| 131,072 keys · random by group | 8.91 | 34.38 | 3.913× | 24/24 |
| 131,072 keys · sorted | 7.20 | 23.63 | 3.427× | 24/24 |
| 131,072 keys · sorted by group | 10.49 | 33.93 | 3.177× | 24/24 |
| 131,072 keys · half miss | 6.80 | 21.65 | 3.161× | 24/24 |
| 131,072 keys · half miss by group | 13.10 | 28.72 | 2.082× | 23/24 |
