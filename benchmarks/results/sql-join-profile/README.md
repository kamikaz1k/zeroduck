# What slowed down the joins?

[Dashboard](../../../PROGRESS.html#joinProfile) · [Worker profiles](profile.md) · [DuckDB and ZeroDuck worker balance](../sql-join-balance/README.md) · [SQL](../../sql/joins/cases.tsv) · [Reproduce](../../sql/joins/profile/README.md) · [Raw summaries](summary.json)

**The strongest opportunities were scheduling and decompression.**
Changing just two ARM64 instructions in the ZeroLang join reader cut
the sum of 18 SQL query medians from **1,125 to 704 ms**. DuckDB took
**1,760 ms** in the same comparison. That moves ZeroDuck from **1.56×
to 2.50×** against DuckDB with no increase in file size.

The candidate selected for the default uses a file-count rule and also
batches CSV output. It measured **2.48×** against DuckDB in the
[three-engine comparison](policy/) and **2.62×** in a fresh [two-engine
repeat](repeat/). Both binaries are **82,576 bytes**. In these
historical tables, current means the [bounded baseline](../sql-joins/README.md)
and candidate means the [buffered reader](../sql-promotion/README.md).
The [shared reader](../sql-compact/README.md) came later.

## How much each change bought

Each row is its own run on the same 18 statements. Times in milliseconds
are sums of separate per-query medians. Read across a row for a controlled
comparison. The comparison reader changes between rows.

| Trial | Comparison | Comparison ms | Test ms | DuckDB ms | Comparison ÷ test | DuckDB ÷ test |
|---|---|---:|---:|---:|---:|---:|
| [Share row groups](claims/) | Current | 1,157 | 961 | 1,795 | 1.20× | 1.87× |
| [Reuse Snappy decoder only](decoder-only/) | Current | 1,140 | 842 | 1,784 | 1.35× | 2.12× |
| [Reuse Snappy decoder](codec/) | Shared row groups | 933 | 721 | 1,808 | 1.29× | 2.51× |
| [Both edits together](combined/) | Current | 1,125 | 704 | 1,760 | 1.60× | 2.50× |
| [File cutoff, decoder and output buffer](policy/) | Current | 1,166 | 730 | 1,813 | 1.60× | 2.48× |
| [Repeat that candidate](repeat/) | — | — | 746 | 1,952 | — | 2.62× |

The candidate saved **435 ms**, or **37.3%** of the current reader's
time. Four statements account for 372 ms of that saving. Without the
two SF10 supplier joins, the other 16 still measured 2.27×. Dropping
the eight short synthetic probes instead leaves 2.40× on the ten larger
queries and 2.55× on their repeat. Six of these ten join projected
real or benchmark facts to artificial lookup tables. Four use TPC-H
supplier and lineitem projections.

### 1. Divide work within files

With ten similar files and eight workers, six workers can finish while
two still have a second file to scan. On the SF10 supplier total, the
median gap between the first and last worker to finish was **106 ms**.
Letting workers claim individual Parquet row groups brought that to
**2.6 ms**. The same change took the elapsed query median from 240 to
184 ms. Other workers do useful work during the gap, so the time saved
is smaller than the gap closed.

The [planner edit](../../sql/joins/profile/build.sh) at `j778` selects
the existing shared row-group scheduler. The join, integer reductions
and order of the final sorted output are unchanged. When there were
100 ClickBench files, workers were already finishing within 6.5 ms of
each other. Extra scheduling work pushed that scan from 97 to 104 ms.

The [32-case layout sweep](layout/) produced 1.00× overall when
comparing the two schedules with the decoder held fixed. On the
supplier query, sharing improved nine files by 1.30× but cost about
5–7% at 32, 48 and 64. The sweep intentionally repeats input paths for
larger counts. The candidate shares work for **up to two files per
worker**, otherwise retaining file claims. The cutoff of 16 fits this
eight-worker experiment. The [follow-up](../sql-join-balance/README.md#scaling-and-shard-sizes)
tested unequal files and four workers. Sharing cost about 3% on five
twelve-file queries at four workers and saved 17% at eight workers.
Both Buffered and Shared keep this fixed cutoff. It can cost time at four workers.

### 2. Reuse a decoder already in the executable

The [worker samples](profile.md) put **87.5%** of the SF10 supplier
total and **85.3%** of the nation grouping in Snappy decompression.
On the filtered lineitem join, a second probe found **3,016** Snappy
samples on the amount column and only **23** on the key.

The join kernel had kept an older loop. A single branch at `k1251`
now goes to `r8778` in the single-table reader, immediately after the
length prefix. The decoder checks the declared length and can process
two small commands together when it has enough input and output space.
Short tails, overlapping copies and unhandled tags retain the ordinary
checks. The [numeric path](../../../engine/MEMORY.md#interior-snappy-commands-for-byte-arrays)
has explicit bounds for the speculative reads. The Zstd entry is unchanged.
Holding scheduling fixed, the supplier total went from 163 to 110 ms,
nation grouping from 185 to 116 ms, and filtered lineitem from 99 to 77 ms.

**Start here.** With the original whole-file scheduler, the
[decoder-only test](decoder-only/) took 26.2% less time across the 18
joins, giving 2.12× against DuckDB. The two query directions measured
2.09× and 2.15×. The ten larger statements alone measured 2.03×.
The unique taxi join was effectively unchanged at 27 ms. This edit
requires no choice of file threshold, worker count or selectivity.

### 3. Batch high-cardinality output

Large sorted results exposed a separate cost in the parent process.
The [buffer trial](buffer/) changed only the projection writer. It
collects complete rows until 32 KiB, the last row, or the requested
LIMIT, then uses the existing checked write. On 131,072 output groups,
median time fell from **138 to 104 ms**. With a missing key it fell
from **120 to 87 ms**. The corresponding supplier queries improved
just 3–4% by paired medians. The emulator counted **5 writes instead
of 1,543** on a fixed 1,543-row result. This helps mostly when producing
the result is a substantial fraction of total work.

## The actual loss against DuckDB

The [original missing-key test](../sql-joins/README.md#keeping-holes-in-the-lookup-table)
had a supplier total that took **265 ms versus 186 ms** for DuckDB.
Excluding one supplier from the build makes a range check alone unsafe.
The candidate still checks the explicit hole. Faster work distribution
and decompression save time without weakening that condition.

In a [fresh three-engine replay](check-extra/) the original reader
won 3 of 24 pairs on that query. The candidate won 21 and beat the
original in all 24. These 12 extra statements are excluded from the
18-join results above. All 12 candidate medians beat DuckDB, eight by
at least 2×. Together they measured **2.55×** by summed medians.

| Selected extra checks | Current ms | Candidate ms | DuckDB ms | Paired current → candidate vs DuckDB |
|---|---:|---:|---:|---:|
| Supplier total with gap | 282.81 | 141.10 | 205.85 | 0.72× → 1.44× |
| Supplier by nation with gap | 249.82 | 133.50 | 273.22 | 1.03× → 2.11× |
| Random keys, 131,072 groups | 128.64 | 102.90 | 151.11 | 1.20× → 1.50× |
| Random keys, 131,071 groups | 131.27 | 100.82 | 138.11 | 1.09× → 1.39× |

## All 18 joins

The first four numeric columns come from the same [three-engine
trial](policy/). Each paired speedup is the median of 24 ratios
of DuckDB time to candidate time. The last column uses independent
measurements of the same candidate. Dividing the displayed milliseconds
gives a different statistic.

| Join | Current ms | Candidate ms | DuckDB ms | Paired | Paired repeat |
|---|---:|---:|---:|---:|---:|
| Taxi · unique keys | 31.43 | 27.11 | 47.20 | 1.74× | 1.85× |
| Taxi · duplicate keys | 43.10 | 38.09 | 57.35 | 1.47× | 1.50× |
| Taxi · duplicate keys by group | 43.20 | 35.68 | 69.61 | 1.93× | 1.84× |
| Lineitem · filtered | 121.61 | 72.99 | 164.00 | 2.21× | 2.23× |
| Lineitem · by group | 203.56 | 124.61 | 212.01 | 1.69× | 1.63× |
| ClickBench · 100 shards | 112.89 | 84.52 | 249.49 | 2.97× | 2.77× |
| TPC-H · 10k suppliers | 15.83 | 9.38 | 19.48 | 2.09× | 2.04× |
| TPC-H · 10k by nation | 16.70 | 10.48 | 27.84 | 2.80× | 2.54× |
| TPC-H · 100k suppliers | 254.09 | 129.45 | 356.10 | 2.80× | 2.91× |
| TPC-H · 100k by nation | 254.44 | 134.75 | 397.90 | 3.09× | 3.70× |
| 256 keys · random | 4.54 | 3.72 | 19.88 | 5.37× | 4.82× |
| 256 keys · random by group | 4.77 | 3.86 | 18.80 | 5.02× | 5.07× |
| 131,072 keys · random | 8.68 | 8.17 | 30.91 | 3.78× | 3.91× |
| 131,072 keys · random by group | 9.44 | 8.30 | 32.34 | 3.95× | 3.84× |
| 131,072 keys · sorted | 8.00 | 7.64 | 23.79 | 3.14× | 3.17× |
| 131,072 keys · sorted by group | 10.67 | 9.88 | 34.17 | 3.38× | 3.52× |
| 131,072 keys · half miss | 7.55 | 7.16 | 23.10 | 3.25× | 3.36× |
| 131,072 keys · half miss by group | 15.17 | 14.50 | 29.05 | 2.17× | 2.19× |

The candidate won all 18 paired medians in both runs, with 14 reaching
2× in each. It won 427/432 individual pairs in the three-engine trial
and 429/432 in the repeat. The repeat's geometric mean was 2.76×.
The summed ratio weights long queries more heavily. Both matter because
eight statements finish in about 4–15 ms each.

## Where more work might pay off

**Grouped filters are promising when matches are scattered.** After
decoder reuse, roughly a third of grouped lineitem worker samples were
in the key probe and another 28% in the measure pass. The separate
[masked loop](../../sql/joins/profile/masked.hex) redirects rejected
rows to a private, unpublished slot beyond the last legal group.
It still checks the signed predicate, range and map holes. This keeps
the loop's control flow similar regardless of which rows qualify.

Always using that loop [backfired on sparse filters](filtered/).
A [second version](../../sql/joins/profile/select.hex) samples 64 evenly
spaced keys on eligible pages of at least 1,024 rows. It chooses the
masked loop for 16–48 sample hits. Both paths process the entire page
again from its original start. The sample influences cost only.

- Across [20 selectivity checks](sampled/), that choice improved summed
  time by 1.20× over the candidate. Around the middle of each range it
  helped all four data sources. Grouped lineitem at 48% matches went
  from 125 to 83 ms versus 197 ms for DuckDB.
- In a separate [18-query test](switch/), the same join went from
  **128 to 79 ms** versus **214 ms** for DuckDB, or **2.48×** paired.
  The whole test improved 1.04× over the candidate and measured 2.69×
  against DuckDB. This version adds 256 bytes.
- The [ordered-key controls](skew/) lost about 1–5% by paired median
  at all eight cutoffs. A clustered sequence can be easy to process
  even when half of it matches. The random missing-key controls improved
  up to 1.38×. Keep the filter separate until a second machine and less
  regular key distributions establish a reliable selection rule.

**Taxi is a weaker bet for small edits.** The unique lookup spent
only 10.1% of worker samples in Snappy. The decoder trial measured
0.98× against the prior reader on this query. Replacing dependent
extrema updates with [conditional comparisons](scalar/) scored 0.95×
over a 20-case scalar sweep. [Branching past arithmetic on a rejected
row](skip/) scored 0.89×. At the taxi cutoff of 100, it lost 20 of 24
pairs. At the much sparser cutoff of 20, it won 19 of 24. Keep the
existing accumulator. For duplicate keys, probe and measure updates
together accounted for 74% of worker samples. A more substantial next
experiment would combine dictionary decoding and lookup while retaining
the different multiplicities and attributes of duplicate keys.

## Correctness and limits

- The Apple Linux ARM64 guest used eight vCPUs, 5 GB and warm files.
  DuckDB 2.0.1 ran with eight threads in a resident CLI with views
  bound to the same Parquet paths. ZeroDuck started a fresh process
  for each statement. Both clocks include SQL parsing, planning,
  scanning, joining, reduction and CSV output. DuckDB setup, creation
  of views and result comparison were outside the clock. See
  [the harness](../../sql/joins/guest.sh) and [build digests](readers.txt).
- All timed outputs matched DuckDB byte for byte. The suite ran in
  both query directions. Each three-engine trial cycled all six
  permutations. The candidate's summed ratio against DuckDB ranged
  from 2.38× to 2.75× by engine order. The two-engine repeat alternated
  the order and measured 2.58× forward and 2.62× in reverse. Host load
  varied. The 2.48–2.62× range describes two runs on one machine.
- Timing binaries contained no sampling code. The guest exposes no
  hardware counters here. Program counter samples suggest where to
  experiment. They cannot establish branch misses or cache stalls.
- The candidate passed [two](buffered-policy-93811.json)
  [seeds](buffered-policy-271828.json) of 400 randomized SQL join
  comparisons apiece. Each seed also included a non-join control,
  two closed-form checks and 87 expected rejections. The
  [ARM64 checks](emulation.log) cover decoder boundaries, file-count
  selection, output, LIMIT and deliberately misleading samples.
- [ZeroLang 0.17.0](proofs.json) with Z3 and Bitwuzla discharged 14
  conditions across six local fragments. Three concern the candidate
  directly — schedule selection, buffer start arithmetic and the
  decoder's literal step. The other three concern experimental
  index clamping, accumulation and sampling stride. The 24 existing
  [proved byte ranges](../sql-joins/proofs.json) are unchanged in the
  candidate. These results leave the complete decoder, full scheduling
  and output loops, integration and whole-reader safety unproved.
  The earlier [ELF verification limitation](../../../verification/README.md#sql-inner-joins)
  remains. Use trusted data and the existing isolation model.
