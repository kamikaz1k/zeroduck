# How ZeroDuck skips work on Parquet reads

**Shared reader.** The [latest comparison](../benchmarks/results/sql-compact/README.md)
checks how sharing Parquet routines reduced the executable from 82,576 to
74,204 bytes. On the 18 joins the new build reached 2.47× DuckDB by summed
medians. Its speed relative to the previous reader varied across matched
runs. Both scans still call the decoder when they read compressed pages.

**Buffered reader.** The [earlier comparison](../benchmarks/results/sql-promotion/README.md)
records 2.04× by summed medians on the primary 18, 1.62× on the additional
14 and 2.62× on 18 joins in independent two-engine runs. All three
measurements include SQL and output. Host load and query selection matter.
The prior figures below stay with their original executables.

**SQL follow-up.** The first [end-to-end comparison](../benchmarks/results/sql/README.md)
starts both engines from the same SQL. On the 18 repeated queries it
measured **2.06×** by summed medians and **2.70×** by geometric mean.
The [SQL thread and charts](sql-thread.md) include the separate 14-query
result and how the findings changed when we rotated three engines.
This article preserves the original positional v47 experiment so the
figures and their underlying measurements stay together.

**Join follow-up.** On a separate set of [18 SQL inner joins](../benchmarks/results/sql-joins/README.md),
the first hash implementation reached 0.95× by summed medians. The
82,576-byte bounded baseline reached **1.58× summed** and **2.06× geometric**.
The key observation was that 100,000 unique supplier keys identified
just 25 nations. For an aggregate by nation, each worker could update
25 totals directly. A supplier assigned to two nations would break that
shortcut. ZeroDuck checks uniqueness after filtering and preserves
every matching dimension row when keys repeat. The [local proofs](../verification/README.md#sql-inner-joins)
cover selected arithmetic, indexing and worker-state updates. The
complete join still relies on differential tests and trusted inputs.

ZeroDuck took 3.44 milliseconds at the median to count hits by nonzero
advertising engine ID across 99,997,497 rows. A single column held the
answer. The Parquet writer had already grouped 97.8 million of those
values into runs, doing much of the counting for us.

I built ZeroDuck with Codex to explore how far an analytical reader
written in [ZeroLang](https://github.com/vercel-labs/zerolang) could go
on one Apple Silicon Mac. On **18 selected Parquet queries repeated
individually**, it reached **2.13× the speed of DuckDB 2.0.1** by summed
median time and **2.70×** by geometric mean. Running the queries back
to back changed the answer to **1.98×**. A different set of 14 queries
came in at **1.71×**.

![ZeroDuck took 3.005 seconds by summed medians against DuckDB’s 6.404. Complete pass medians were 1.98× and 1.71×.](figures/01-headline.png)

## What ran

The [48,740-byte executable](../engine/table.hex) opens files, parses
Parquet metadata, decompresses pages, evaluates predicates and combines
worker results. Its source is hand-written ARM64 instructions and data
in hexadecimal. ZeroLang packs the bytes and supplies the verification
tools. Bash handles the prompt and the test harness runs outside the query.

This is a specialized reader. The benchmark gives ZeroDuck
[explicit operators and column names](../benchmarks/results/goal/v47-drivers/benchmarks/vm/scan_cases.sh)
and gives the [stock DuckDB CLI](https://github.com/duckdb/duckdb/releases/tag/v2.0.1)
SQL. DuckDB also parses, binds and plans that SQL during the timed call.
At the time of the positional study the prompt accepted only a filtered
count and sum template. The [current SQL prompt](../README.md#try-sql-in-a-minute)
can execute all 18 statements. The earlier results measure the whole difference between
these two ways of answering a question. They cannot isolate the effect
of the language or tell us which instructions DuckDB should change.

Twelve queries used the 100 original ClickBench shards with 99,997,497
rows. Three checked for nonempty strings on smaller Snappy projections.
Three more computed filtered aggregates on projections of NYC taxi, Hits
and SF10 lineitem data. The labels refer to adapted queries. This selection
covers a fraction of ClickBench and was used during development.

## Count the runs that the writer already found

Q8 asks how often each nonzero advertising engine ID appears. Parquet
can store a dictionary of actual values and refer to each by a small
integer. It can then encode a sequence of identical integers as an ID and
a repeat count. Suppose dictionary entry 3 means advertising engine 42
and the next run is 5,000 copies of 3. The reader can add 5,000 to bin
3 with one update. A filtered count can instead add the run length
multiplied by a precomputed zero-or-one decision for that entry.

That transformation preserves the answer because every row of the
run has the same value and the same predicate result. It would be
incorrect to carry bin 3 into the next dictionary unchanged. There, 3
might mean engine 17. ZeroDuck combines counts by the actual group
value across dictionaries. Its [specialized path](../engine/MEMORY.md#integer-dictionary-filtering-and-aggregation)
requires a small dictionary and an all-present page. It checks IDs
and run lengths, handles packed IDs separately, excludes padding and
uses the general decoder for nullable pages.

The [encoding census](../benchmarks/results/goal/id-rows.csv) found
**97,801,924 rows in 168,524 runs** and 2,195,573 packed IDs. The compressed
column chunks totaled just **956,306 bytes**. The result had 18 groups
covering 630,500 qualifying rows. A query on shuffled, high-cardinality
values has far less to gain from this approach.

In [six paired trials](../benchmarks/results/goal/mask-panel.csv), Q8
fell from 16.96 ms in v32 to 3.02 ms with the dictionary changes in v33.
The filtered count, Q2, fell from 19.48 to 3.64 ms. Both won all six
pairs. An [archive replay in both orders](../benchmarks/results/goal/advertising-replay.md)
confirmed the change. In the later v47 comparison, the Q8 median paired
speedup against DuckDB was **8.97×**. That comparison includes all the other
differences between the engines too.

![Sorted paired speedups for all 18 queries range from 1.41× on Q15 to 8.97× on Q8. Thirteen reached at least 2×.](figures/02-all-queries.png)

## Save the most time where the bytes are

That 8.97× win saved **28 ms**. Q21 saved **1,304 ms** by searching for
the lowercase string `google` in URL values. This one query accounts
for **38.4% of the 3.399 seconds saved** across the 18 medians. Dropping
it as a sensitivity check brings the summed speedup down to **1.85×**.

The URL column contained 9.04 GB of payload and 2.62 GB of compressed
chunks. Only 15,911 rows matched. DuckDB evaluated `URL LIKE '%google%'`
as text. ZeroDuck searched for literal bytes. An [independent replay](replay.json)
validated all the URLs as UTF-8 and reproduced the same count with
PyArrow. That equivalence is specific to this literal and these files.
Wildcards, case folding and collations would need their own semantics.

The reader can test 16 or 32 possible starts together. A match for
`google` must begin with `g` and end with `e`. A candidate like `goggle`
passes those two tests but fails at the third byte. The reader can use
that third byte in future tests. Every real match still has to pass.
Surviving positions get an exact check, and after a failure the search
resumes one byte after the candidate so overlapping matches survive.
[Window bounds](../engine/MEMORY.md#interior-snappy-commands-for-byte-arrays)
keep both vector reads inside the current value.

The [historical replay](../benchmarks/results/goal/substring-replay.md)
shows Q21 falling from 1,247 to 570 ms between v32 and v34 as both
search and Snappy decoding changed. The later adaptive comparison
helped most on [repetitive artificial misses](../benchmarks/results/goal/find-adapt-steps.md).
It was flat on Q21 in that trial, reached [1.14× in another](../benchmarks/results/goal/find-adapt-hybrid.md)
and lost on a short `abac` case. The [final CPU profile](../benchmarks/results/goal/v47-profile.md)
placed **86%** of 17,274 samples in Snappy decompression and **9.6%**
in substring search. Attributing the final 3.51× advantage to a clever
string comparison alone would miss where most of the time went.

![Q21 saved 1,304.4 ms, Q14 saved 682.1 ms, Q15 saved 223.9 ms and Q8 saved 28.1 ms.](figures/03-time-saved.png)

## Give each distinct pair one place to count

Q14 asks for the number of distinct users per search phrase. If two
workers each see user 7 search for the same phrase, adding their local
distinct counts would count that user twice.

ZeroDuck gives identical phrases a common reference after checking their
length and full bytes. Workers route each pair of phrase reference and
user ID to one of 64 partitions. Each partition has one reducer that
checks both fields for equality in a private set. Different pairs can
hash to the same slot without becoming equal. A user can count once
for each distinct phrase. NULL measures contribute zero.

This trades shared writes during the scan for memory and a later
reduction step. The [parallel path](../engine/MEMORY.md#partitioned-grouped-distinct-in-v44)
can reserve an extra 520 MiB of virtual address space. If a partition
fills, the reader can replay it through the shared set. A bounded probe
that runs out of slots sends that pair through the shared path. Keeping
the set insert-only makes later copies follow the same decision.

In the [v43 to v44 comparison](../benchmarks/results/goal/combined44-pair.md),
the combined changes took Q14 from 1,385 to 608 ms and Q9 from 913
to 335 ms. The Q14 [full-result check](../benchmarks/results/goal/v44-pairs.csv)
covered all 6,019,102 groups, including those outside the top ten.
The benefit depends on how much duplication, contention and skew the
data produces. The same experiment lost to DuckDB on a wide composite key.

## How much of that is proved?

Consider the histogram update. If the index is less than 256, the
2,048-byte buffer is writable and the run fits the remaining rows, the
checked store writes the selected eight-byte bin, preserves everything
outside it and subtracts the run length. Another proof checks how the
preceding block computes the updated value with 64-bit arithmetic.
Letting index 256 through or adding one per run instead of its length
produces a counterexample.

The [ZeroLang proofs](../verification/README.md) also cover the first
candidate in a nonempty search mask, the last legal window, the exact
suffix loop and byte equality for keys up to 1 MiB. **34 successful
proof receipts** cover 32 specifications, including two standalone kernels
checked twice. The reader code shared by the three tested executables
has 21 checked ranges spanning 197 instruction positions. The solvers
refuted 13 deliberately false specifications. Separately, 8,966 emulator
executions exercised concrete inputs and connections between blocks.

A **whole-reader proof** would have to establish that every caller
actually supplies those valid buffers, failed reads propagate, workers
agree on ownership, and the output implements the requested query.
The proofs leave gaps in decompression, mask generation, synchronization
and control flow. ZeroLang 0.17.0 stops at `UADDLP` in the vector count.

The **ELF check** comes even earlier. ELF is the Executable and Linkable
Format. Its headers tell Linux where to load the program and which
permissions to use. All three frozen binaries lack an explicit stack
permission declaration, so [ZeroLang's verifier](https://zerolang.ai/docs/cli/verifier-and-catalog)
stops at file offset 64. One running Linux process showed a writable,
non-executable stack. That observation applies to that process. A new
binary would need the declaration and an accurate map of code, data and
branch targets. **Use trusted, well-formed, immutable files only.**

**Follow-up on the SQL build.** The [57,008-byte SQL executable](../benchmarks/results/sizes/README.md)
declares stack permissions. Moving its constants out of executable code
in a separate test preserved all 18 answers. That exposed [further limits
in ZeroLang 0.17.0](../verification/reader/README.md), including the
unsupported vector count and missing function-call semantics.

We also [timed a different way to count](../benchmarks/results/verification/aggregate/README.md).
The alternate count has a local arithmetic proof. Early results looked
faster, but two queries that never ran the changed instructions accounted
for 85% of the apparent gain. In 576 paired timings on the six queries
that reached those instructions, the alternate won 285. We kept the
original code.

**Proof update for the original loop.** [ZeroLang PR #847](https://github.com/vercel-labs/zerolang/pull/847)
adds the three pairwise addition instructions the reader uses. The
[separate proof run](../verification/reader/PAIRWISE.md) checked how the
original code updates each counter and accumulates signed and unsigned
values. All 16 affected instruction sites now have a model. The rest
of the loop still requires widening shifts and invariants. The timing
figures above use the same executable as before.

## What happens if the next query is different?

All timings used the same local Parquet files inside an eight-vCPU,
5 GiB Linux ARM64 guest. ZeroDuck launched a fresh process per query.
DuckDB kept a CLI open with eight threads. Both had to return their
results. [Each timed result was checked](../benchmarks/results/goal/v47-drivers/benchmarks/vm/scan_trials.sh).
An untimed replay reproduced all 18 answers after disabling DuckDB's
filter pushdown and Parquet page index. PyArrow independently checked
Q2, Q8 and Q21 on all 100 original shards.

Across three campaigns, each query ran in 48 alternating pairs after
warmup. ZeroDuck won **829 of 864 pairs**. Summing each engine's 18
medians gives 6.404 s for DuckDB and 3.005 s for ZeroDuck, a **53.1%
reduction**. The geometric mean gives a 3 ms query and a 500 ms query
equal weight by taking each query's median paired speedup. The two
statistics answer different questions.

The order mattered. Splitting the same timings by which engine ran
first in a pair gives **1.86× with DuckDB first** and **2.32× with
ZeroDuck first**. There were 432 pairs each way. All three campaigns
showed this pattern. Because the order flipped on each round, the
engine that went first had also just finished the preceding round.
That schedule mixes run order with immediate reuse. The measurements
alone cannot tell us why the gap appeared.

With complete lists, each engine finished all the queries before the
next engine started. On the same 18, the middle half of pass ratios ran
from 1.48× to 2.64×. ZeroDuck reached 2× on 78 of 168 passes and lost
to DuckDB on 13. The other 14 queries used the last eight ClickBench
shards, overlapping the original data. They cleared 2× on 42 of 204
passes. Neither experiment establishes a consistent 2× for a changing
workload. In a [separate cold-file test](../benchmarks/results/goal/v47-cold.md),
Q6 dropped to 0.62×.

![Of 168 passes on the 18 queries, 13 lost, 77 won by less than 2× and 78 reached 2×. The other 14 split 14, 148 and 42 across 204 passes.](figures/04-complete-passes.png)

The best reason to stop tuning on this Mac came from a
[control experiment](../benchmarks/results/goal/controllists47.md).
Two byte-identical ZeroDuck executables measured **1.94× and 2.08×**
against the same DuckDB runs by summed medians. Picking the winner
would have rewarded a change of zero bytes.

The idea I'd carry forward is to look for work the writer has already
done. A run length can replace thousands of increments. A cheap byte
test can reject impossible matches. A partition can give one worker
responsibility for each distinct pair. I'd test those ideas next with
the binaries frozen, a second ARM64 machine and queries chosen before
seeing the timings.

[Measurement details and reproduction](method.md) · [All 18 results](queries.csv) · [Paired timings](pairs.csv) · [Complete passes](passes.csv) · [Verification record](../verification/README.md)
