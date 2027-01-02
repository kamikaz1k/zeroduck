# What happens when grouped counts and joins fill their tables?

2 January 2027 · [All times](timings.md) · [Native execution](../../../engine/sql/adaptive/README.md) · [Matched answers](check.jsonl) · [Machine-readable summary](summary.json)

The previous 74,672-byte reader (`sparse`) and the new 79,216-byte
reader (`adaptive`) ran on the same local Parquet files. The new reader
keeps direct updates where possible. An ordinary probe and reduction
implements the same operation. One integer grouping key with COUNT(*)
can use local disk, and oversized integer aggregate joins can retry with
a smaller dimension window. The tests include failures in both paths.

## Where the time goes

| Example, median ms | Previous | Default | General | Shared lookup | DuckDB | Iceblood |
|---|---:|---:|---:|---:|---:|---:|
| ClickBench ad engine counts | 4.83 | 4.80 | 29.35 | — | 134.81 | 14.20 |
| 256 dictionary entries | 0.90 | 0.84 | 2.65 | — | 37.60 | 5.98 |
| 257 dictionary entries | 2.62 | 2.47 | 2.51 | — | 34.76 | 5.72 |
| Supplier join, SF10, one total | 174.60 | 175.67 | 398.24 | 215.31 | 514.21 | 227.93 |
| Supplier join, SF10, 25 nations | 185.21 | 186.66 | 399.48 | 211.00 | 609.93 | 341.43 |
| Taxi join with duplicate keys | 57.38 | 57.52 | 57.34 | 57.28 | 139.84 | 75.94 |
| 131,072 dimension keys, 23 groups | 6.25 | 6.20 | 18.36 | 6.28 | 35.82 | 8.52 |
| 131,073 dimension keys, 23 groups | Refused | 14.92 | 28.49 | 15.42 | 37.24 | 9.04 |
| 131,073 non-NULL output groups plus NULL, LIMIT 3 | Refused | 93.86 | 92.56 | 93.09 | 42.47 | 5.91 |

**Grouping.** The general control bypasses selected dictionary and
all-defined shortcuts. With repeated low-cardinality entries the normal
reader can accumulate an ID histogram before visiting the global table.
With 257 entries it returns to general probes. The generated inputs change slightly
at that boundary, so compare the controls within each row. On the ClickBench example disabling these shortcuts costs about 6×
and changes which engine wins. This control changes multiple shortcuts
together. It does not identify their individual costs.

**Joins.** Shared lookup preserves the choice of aggregate state while
forcing a shared dimension hash lookup. The general strategy retains
per-key contributions. On the single-total supplier query shared lookup took about
40 ms more than the default. Per-key reduction added about 183 ms over
shared lookup. This is a larger cost than choosing the lookup table.
When grouping by nation, the strategy can update 25 nation totals
directly as workers read 59,986,052 line items. Retaining totals for
100,000 supplier IDs first costs another 188 ms over shared lookup.
The taxi case already requires the general reduction. None of these
differences isolate language or compiler speed. The controls use the
same parser, decoder, scheduling, state layouts and final output code.

**Do the original fast paths still work?** These are sums of medians
in milliseconds across the 22 [key layouts](timings.md#original-key-spacing-controls).
The default was within 0.6% of the previous reader in both sets. Wide
keys already use the shared lookup. The bigger cost comes from storing
and merging a partial for each matching key.

| Join layouts | Previous | Default | General | Shared lookup | DuckDB | Iceblood |
|---|---:|---:|---:|---:|---:|---:|
| 8 compact | 49.74 | 50.02 | 217.60 | 60.41 | 330.97 | 93.87 |
| 14 wide | 116.92 | 116.92 | 394.44 | 116.64 | 570.65 | 196.39 |

**Skew and collisions.** With 4,096 keys spaced by 2³² the old group hash
had poor dispersion. Full-width mixing reduced the median from 115.72
to 15.80 ms. DuckDB took 30.67 ms and Iceblood 4.60 ms. Timing the
contiguous counterpart (2.18, 1.43, 31.28 and 4.48 ms respectively)
keeps the sensitivity visible. These controls preserve key multiplicity.
The file contents and encoded sizes need not be identical across layouts.

**Capacity.** The output-overflow test deliberately makes many labels
from a heavily duplicated dimension key. Even with only three fact rows
and LIMIT 3 the engine combines every group before returning the first
three. The 64-byte spill record is expensive. In this example Iceblood
wins by a wide margin. On a different case with 1,048,577 selected
dimension rows and just two groups, the default took 35.37 ms against
34.90 and 8.17 ms. A single additional key is not a performance model
for a petabyte join. Each additional successful window rescans the facts.
The 131,072-key fixture has one fact file. The 131,073-key fixture
splits those rows across two files with different encodings. These
tests measure real boundary cases and cannot isolate the cost of replay.

**Local writes.** The [join recording](joins.jsonl.gz) includes Linux
`ru_oublock` counters. With 131,073 build keys and 23 groups, both
ZeroDuck paths and DuckDB reported a median of 8 output blocks each.
Iceblood reported 16. With 131,073 labels plus NULL and LIMIT 3, both
ZeroDuck paths reported 32,792 blocks (about 16 MiB), DuckDB 8 and
Iceblood 16. The counters include result files and scratch. They are
evidence of local write traffic, with no direct measure of physical
device writes or peak disk use. The queries made no object-store writes.

## Existing queries and variability

[The original 36](timings.md#original-workload) comprise 18 single-table
and 18 aggregate join queries. Summed medians were 5.61 s for the previous
reader, 5.41 s for the current reader, 16.19 s for DuckDB and 7.77 s for
Iceblood. The geometric mean of previous/current ratios is 1.009. For
joins alone it is 0.995. Treat the two ZeroDuck builds as close overall.
A small change in the total cannot establish that every path is faster.

The [offline test](../../single_node/test_single_node.py) flags a case
for review if the median within-round slowdown exceeds 4% in **both**
elapsed and CPU time, independently in each of the two balanced launch
cycles. It checks the original queries, strategy tests and spacing
controls wherever the previous reader could answer. Each cycle places
each engine in every launch position twice. This is a practical review
rule for these recordings. It can miss smaller changes, effects masked
by noise, and regressions confined to waiting for I/O. The tables retain
all individual cases regardless of the threshold.

Only `join-miss-groups` triggered the review. Its original paired
slowdowns were 8.71% elapsed and 8.89% CPU. A [96-round check](timings.md#follow-up-on-missed-matches)
with two copies of each build, DuckDB and Iceblood measured +0.18%
elapsed and +0.04% CPU. The two copies of each identical binary differed
by 3.58% and 4.25% in elapsed time. This check also included a scalar
miss query and a grouped random-key query. The larger slowdown did not
repeat. The original result still contributes to the 36-query total.

Iceblood finished faster than ZeroDuck on three of the original 36
queries. Those were `users100`, `report-Q15-100` and
`join-lineitem-groups`. DuckDB had a higher median than ZeroDuck on
each original query. The [overflow examples](#where-the-time-goes)
show different rankings when the amount of state changes.

Moving the fact-plan load out of the key loop recovered about 1.6% CPU
in a separate [40-round comparison](timings.md#moving-the-plan-load-out-of-the-fact-loop).
The final reader used less CPU than the prototype on 19 of 22 key layouts
and less elapsed time on 17. This change replaces a taken branch and
a repeated load with a test of the cached address. The retry code runs
only during a windowed build.

### What the first prototype exposed

An earlier prototype (SHA-256 starts `f14fd884`) was tested before
the plan-load change. Its eight-round run identified nine cases slower by more than
4% using the ratio of medians. We repeated these and two grouped controls
twice for 24 rounds each. All 48 rounds are in the supplementary table.
The first repeat emitted its complete end marker before a host-shell
error after the guest command. The wrapper was edited during execution.
The verifier checks all samples and the end marker, and the independent
second run completed normally. No repeat replaces an original observation.

The large URL and search-phrase queries were particularly variable.
The [identical-copy check](timings.md#how-much-do-identical-binaries-vary)
runs two copies of each binary in the same round as the references.
This measures run-to-run spread and can reveal effects that reverse sign.
The URL query moved from a paired 13.23% slowdown to a 4.89% speedup.
Copies of the same binary differed within a round by a median 23–32%.
These are historical diagnostics, excluded from the final 16-round
workload. For both the URL and search-phrase query, [instruction traces](../../../tests/sql/check_adaptive.py)
on small Snappy and Zstandard fixtures with and without dictionaries match
the previous reader's worker blocks byte for byte. That check excludes
the frontend and parent, and cannot rule out a small timing regression.
See [summary.json](summary.json) for elapsed and CPU time.

## Correctness comes first

- The independent [fixture generator](../../../tests/sql/adaptive_cases.py)
  computes answers from the source rows with Python integers. It enumerates
  matches including duplicates, skips NULL join keys, tracks defined
  measures separately and ranks only completed groups. For output without
  a total ordering the verifier allows SQL-permitted permutations.
- The default and forced-general readers, DuckDB and Iceblood each matched
  **335 answers**. These include 59 grouped counts, 92 join cases and 184
  [transformation and capacity cases](../../../tests/sql/join_transforms.py).
  The forced shared-lookup control also passed every join. Small-table
  controls exercise repeated spill passes and a failed wide attempt.
  File-list SQL matched 57 grouped cases and rejected the two unsupported
  inline file lists. It has no join interface.
- The [guest checks](../../../tests/sql/adaptive_guest.py) include 104
  additional budget, malformed-input, command and prompt checks. Scratch
  zero was also tested against fitting and overflowing queries. Injected
  errors in emulation cover worker exits, signals, partial I/O, interrupts,
  disk exhaustion and damaged run headers. These are internal ZeroDuck
  controls. Neither reference uses the same protocol.
- The old sort could overlap the histogram at 131,072 distinct non-NULL
  keys **plus NULL**. This caused a process crash. That historic failure
  is outside all timings. The current image sorts the complete result
  without a spill. [Instruction checks](proof.json) and the [window model](model.json)
  leave whole-reader verification open at ELF byte 976.

## Measurement contract

One Linux ARM64 guest, 5 GiB total memory, one engine process tree at
a time. Each inherits the same four-CPU affinity and children cannot
escape the guest budget. DuckDB 2.0.1 and Iceblood 0.5.0 receive four
threads or workers and a 3 GiB internal memory setting each. ZeroDuck
uses its fixed mappings and up to 256 MiB combined logical scratch file
length by default. DuckDB has a 2 GiB temp quota. Iceblood receives a
temp directory. Internal quotas and worker counts are engine-specific.
Each fresh process parses SQL, binds inputs, executes and writes CSV.
ZeroDuck accepts an ordered argument list for joins. The other CLIs
resolve the same paths in SQL. The benchmark excludes the user shell
except where explicitly marked.

The harness verifies the complete expected answer for every engine
before timing any query and again before accepting each measurement.
Refused means the old reader exited 2 without output. A dash marks an
inapplicable lookup control. Each timing cycle rotates and reverses
launch order so every participant occupies each seat equally often.
The ordinary query runs include a preflight, use the normal Linux page
cache and do not enforce file residency. The archive working set is
larger than guest memory. There is no persistent engine session, remote
traffic, object write or distributed worker in this study.

The separate five-row startup probe uses one CPU, 24 rounds covering all
permutations of the four launchers and verified page residency for the private
executables, relevant scripts and input. Cold evicts those file pages.
Other libraries and the host cache may remain warm. The clock ends at the
first observed Parquet open for startup and at exit for the first answer.

## Reproduce

Replay the saved evidence without the guest or any Parquet download.

```sh
python3 -B -S benchmarks/single_node/adaptive_report.py
.venv/bin/python -B workspace/check.py single-node adaptive-report
```

For a native rerun, prepare the [Apple Linux guest and pinned tools](../../single_node/README.md)
and run these commands from the repository root. The timing lanes need
the local archive and the pinned Iceblood executable. An offline check
without the Iceblood archive explicitly records it as unmeasured.

```sh
bash tests/sql/layout.sh
bash benchmarks/single_node/adaptive.sh check
bash benchmarks/single_node/adaptive.sh groups --cycles 2
bash benchmarks/single_node/adaptive.sh joins --cycles 2
bash benchmarks/single_node/adaptive.sh spacing --cycles 2
bash benchmarks/single_node/adaptive.sh archive --cycles 2
bash benchmarks/single_node/adaptive.sh archive --twins --cycles 8 --only \
  join-random-groups join-miss join-miss-groups
bash benchmarks/single_node/adaptive.sh startup
# Apply the earlier diagnostic workloads to the current build if needed.
bash benchmarks/single_node/adaptive.sh archive --cycles 3 --only \
  regions adgroups adcount MobilePhoneModel google100 report-Q14-100 report-Q15-100 \
  join-taxi-multi join-lineitem join-small join-ordered-groups
bash benchmarks/single_node/adaptive.sh archive --twins --cycles 2 --only \
  adgroups google100 report-Q14-100 join-supplier10
```

The runner emits JSON lines on stdout. The gzip recordings retain the
preflight stamps, per-round launch order, wall time, CPU, RSS and block
counters. The final build's timing lanes record the answer
digest and row count for every trial. The earlier prototype's first run,
two repeat runs and plan-load experiment retain the answer hashes per
case. Those runs also performed the comparison on every timed result
in the runner. The identical-copy run retains per-trial hashes. The [offline audit](../../single_node/adaptive_report.py)
checks the release pins, original SQL, [generated oracle](oracle.json),
trial counts and order, capacity refusals and startup page receipts.
