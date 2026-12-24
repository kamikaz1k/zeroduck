# ZeroDuck and DuckDB starting from the same SQL

This study uses the 57,008-byte single-table release. For the current
82,576-byte reader, see [SQL joins and the single-table reruns](../sql-promotion/README.md).

On **18 selected Parquet queries** after warmup, ZeroDuck took
**2.832 s** by summed query medians versus **5.844 s** for
[DuckDB 2.0.1](https://github.com/duckdb/duckdb/releases/tag/v2.0.1).
That is **2.06×** by summed medians, **2.70×** by geometric mean and
**2.04×** by raw total time. Each call included SQL parsing, binding,
planning, scanning, aggregation and CSV output. The two engines received
the same [original statement text](archive.tsv), including file lists.

All 18 paired medians favored ZeroDuck. **13 of 18** reached 2×.
Every result matched the previously checked answer. There were **840 wins
in 864 timed pairs**. The automated checks retained every timed observation,
including the slow ones. These are measurements of selected queries on
one Apple Silicon Mac in an eight-vCPU Linux ARM64 guest with 5 GiB of
memory. They do not establish general DuckDB compatibility or a consistent
2× advantage for arbitrary SQL.

[Interactive history](../../../PROGRESS.html#sqlStudy) · [Method and rerun instructions](../../sql/README.md) · [Supported SQL](../../../engine/sql/README.md) · [Queries](queries.csv) · [Pairs](pairs.csv) · [Lists](lists.csv) · [Host load](pressure.csv) · [Full audit](summary.json)

The [capability table](../../../engine/sql/CAPABILITIES.md) and
[38 checked examples](capabilities.json) show which other forms work.
Use `python3 publication/sql_recalculate.py` from the repository root to
check the headline arithmetic with Python 3.10 or later.

![SQL parsing and planning included. Summed medians of 2.832 s against 5.844 s, with median full lists at 2.37× for the 18 and 1.66× for the other 14.](../../../publication/figures/sql/01-headline.png)

## Which queries drove the result

The two time columns are medians in milliseconds. Speedup is the median
of 48 paired DuckDB / ZeroDuck ratios. Dividing two rounded medians can
give a different number. The final column counts faster ZeroDuck calls.

| Query | ZeroDuck ms | DuckDB ms | Speedup | Wins / 48 |
|---|---:|---:|---:|---:|
| NYC taxi | 11.60 | 31.65 | 2.726× | 48 |
| Hits regions | 4.51 | 9.67 | 2.068× | 48 |
| SF10 lineitem | 52.99 | 141.62 | 2.598× | 48 |
| Q2 count | 4.46 | 31.39 | 7.137× | 48 |
| Q8 grouped count | 3.75 | 30.74 | 8.538× | 48 |
| URL nonempty | 11.66 | 58.35 | 4.999× | 47 |
| Title nonempty | 40.36 | 87.94 | 2.138× | 48 |
| Model nonempty | 1.14 | 4.53 | 3.936× | 48 |
| Q37 URL ranking | 29.09 | 58.36 | 1.975× | 48 |
| Q38 Title ranking | 15.44 | 39.02 | 2.559× | 48 |
| Q5 distinct users | 122.19 | 365.21 | 2.903× | 48 |
| Q6 distinct phrases | 330.14 | 494.01 | 1.582× | 46 |
| Q13 phrase ranking | 336.75 | 505.65 | 1.536× | 42 |
| Q21 URL contains | 444.08 | 1581.55 | 3.502× | 47 |
| Q9 distinct users by region | 267.36 | 504.23 | 1.913× | 48 |
| Q11 distinct users by model | 68.81 | 136.97 | 2.237× | 48 |
| Q14 distinct users by phrase | 552.85 | 1023.40 | 2.008× | 43 |
| Q15 engine and phrase ranking | 534.87 | 739.53 | 1.414× | 39 |

**The largest ratio and the largest saving came from different queries.**
Q8 can count compressed runs of repeated advertising IDs and saved 27 ms.
The URL substring scan saved 1.137 s, **37.8%** of the total saving.
Omitting that one query lowers the summed speedup to **1.785×**. Removing
both Q21 and Q14 leaves **1.765×**. The most expensive remaining ZeroDuck
calls are grouped distinct users by phrase and the two-key frequency report.
See [why the physical reader wins](../../../publication/README.md) for the
earlier experiments on the same files.

## Order, pressure and query mix

The three complete [campaigns](workers/) measured **2.101×, 1.999× and
2.174×** summed. The pooled figure uses all 48 pairs per query before
taking medians. With DuckDB first in a pair the result was **1.925×**.
With ZeroDuck first it was **2.191×**. Query order alone split the
pooled result into **2.169× forward** and **1.989× reverse**. The first
engine in a timed pair also ran immediately before that pair. This design
balances positions but cannot attribute the split to cache state alone.
System load and paging include other applications on the host.

**Complete lists** tell a different story from individually repeated
queries. The median ratio of [12 paired lists](lists.csv) was **2.37×**.
The ratio of all list totals was **2.22×**. ZeroDuck was faster on
**11 of 12** passes and reached 2× on **9 of 12**. Individual passes
ranged from **0.96× to 3.29×**. Each engine ran all 18 queries in
sequence before switching. A pass adds its measured statement times.
The median ZeroDuck list took 4.36 s and the median DuckDB list took
10.58 s. Both exceed the sum of medians for repeated individual queries.
The files and intermediate structures compete for guest memory across
queries. We did not flush the cache or measure exact page residency.

Twelve adapted queries scan all 100 original ClickBench files containing
99,997,497 rows. Three nonempty checks use smaller Snappy projections.
The remaining three aggregate NYC taxi, Hits and SF10 lineitem projections.
All [140 input files](inputs.log) were checked against the original
[guest](../vm/files.sha256) and [projection](../arm-scan/apple-holdout.sha256)
manifests. Both the reader and the workload evolved during development.
This is a fixed regression suite with overlapping data across tests.

## What changed in the SQL reader

The first implementation used a real binder and the same exact-set
reducers as the positional reader. It exposed a difference that was
invisible on this dataset. The old positional Q9 call used `IS NOT NULL`
on the grouping key. The actual SQL has no WHERE clause, so it must also
return the NULL group if one exists. The SQL planner initially emitted
`k IS NOT NULL OR k IS NULL` to retain every row.

That extra term changed two paths.

1. On an all-defined page the second term is redundant. The earlier
   decoder stopped using the dictionary shortcut anyway. The SQL reader
   now checks that every row is defined before taking that shortcut.
   A page with even one NULL keeps the general evaluation. In the
   [single-shard diagnostic](bringup/one-shard.csv) the original CPU
   medians were 20.0 and 24.5 ms with one and two terms. With the page
   change both were 19 ms. This did not explain the entire multi-file gap.
2. The worker launcher still accepted only one primary comparison when
   sharing an address space. Workers protected their own stacks, but the
   copied end pointer was hard-coded for one predicate. The SQL reader
   checks the entire range and transports the real offset into every
   private frame. Both terms survive. The [six-order comparison](change.csv)
   kept the SQL identical. Q9 dropped from 492.94 to 284.71 ms, winning
   10 of 12 paired calls against the earlier SQL build. DuckDB took
   539.48 ms. The median paired improvement between the SQL builds was
   1.62×. The suite scored 2.25× against DuckDB in that comparison,
   versus 2.02× for the first SQL build.

The [first SQL build](direct/) also had a separate set of 864 pairs
at 2.07× summed and 2.62× geometric. Full lists had a 2.10× median.
The controlled Q9 improvement is clearer than any change between whole
campaigns. The [release](workers/) also accepts `LIKE '%'` and applies
compound integer filters before scalar distinct insertion. It was fixed
before the three release campaigns began. No query score selects a plan.

[Seven local proofs](release-proofs.json) include the page-mask checks,
the worker range test, the offset arithmetic and the signed comparison
fold. Removing the all-defined premise refutes the page simplifications.
[Proof limits](../../../verification/README.md#sql-frontend-and-workers)
and [memory layout](../../../engine/MEMORY.md#sql-executable) describe
the rest of the assumptions. The executable as a whole is unverified.

## Does SQL change the timing?

The [two alternative SQL forms](../../sql/cases.tsv) have the same
checked results on these files. Both engines received identical text
within each run. The shorter statements remove some presentation layers.
The `FROM t` run also moves DuckDB's view creation outside the timer.

| Input to both engines | Pairs | Summed | Geometric | All elapsed | Summed without Q21 |
|---|---:|---:|---:|---:|---:|
| [Original SQL and paths](workers/) | 864 | 2.063× | 2.697× | 2.036× | 1.785× |
| [Short SQL and paths](paths/) | 216 | 2.238× | 2.796× | 2.165× | 1.883× |
| [Short SQL over t](bound/) | 216 | 2.125× | 2.714× | 2.051× | 1.725× |

These runs happened at different times. Median one-minute system load
was 17–31 across the six original runs, 34–36 with the shorter path
queries and 36–56 with the view. The measurements cannot isolate the
cost of building an expression or resolving a filename.

The [three-engine experiment](release-cross.csv) instead rotates the
same statements against the previous positional v47 and a common DuckDB
call in all six orders. Across 216 matched triples the summed medians
were **2.655 s for ZeroDuck SQL, 2.683 s for v47 and 6.120 s for DuckDB**.
That is 2.305× and 2.281× respectively against DuckDB. The SQL reader won
99 of 216 pairs against v47. Its geometric mean against v47 was 0.985×.
The changed worker paths and NULL handling also distinguish the readers.
A 1% difference in these sums gives little reason to favor one over the
other on speed alone.

The split by which of SQL or DuckDB ran earlier narrowed to 2.236×
and 2.279×. Each engine followed each other engine three times per block,
including the boundary after warmup. When both followed v47 in their
respective calls, the summed figure was 2.522× in 72 matched triples.
When each followed the other it was 2.444× in 72 triples. These small
[order subsets](predecessors.csv) can illustrate variability but cannot
establish the cause. Pooling samples before taking medians means the
pooled score can fall outside the two order-specific scores.

The [complete lists in that same design](release-lists.csv) show why
a consistent 2× claim would be too strong. SQL had a **1.971× median**
and **1.941× total** against DuckDB. Positional v47 had 2.159× and
2.075×. SQL won 11 of 12 against DuckDB and cleared 2× six times.
SQL and v47 won six passes apiece against one another. Their matched
list ratio had a 1.023× median in SQL's favor. Adding all elapsed time
instead favored v47. Dividing the medians of ratios is a poor way to
compare the two readers.

[Subtracting the URL scan](list-sensitivity.csv) helps explain the
spread. In the fifth forward pass ZeroDuck took 9.825 s against DuckDB's
9.428 s. Q21 alone took 5.131 s against 2.385 s. The remaining calls
took 4.695 s against 7.043 s. Across all 12 three-engine passes, the
median ratio after subtraction is 2.03×. In the original two-engine
test it is 2.35×. ZeroDuck still loses one of those passes without Q21.
These calculations use the measured calls on either side of Q21.
Actually skipping the call could change which pages stay in memory.

## A separate workload on the same files

The [other 14 queries](../../sql/other.tsv) change grouping keys,
distinct columns, ranks and byte predicates on eight original ClickBench
shards. This is an additional test of the execution paths. The files
overlap the original suite and earlier tests used these query shapes.
[All 224 pairs](other-pairs.csv) agreed on the answers. ZeroDuck had the
faster median for 13 queries and reached 2× for five. By summed medians
it took **733 ms vs. 1,328 ms** for DuckDB, or **1.81×**. The geometric
mean was **1.95×**, and total elapsed time gave **2.01×**.

The largest ratio was **8.97×** for the URL prefix test. Ranking titles
by distinct users saved 222 ms, the largest absolute saving. Grouping
by browser minor version and operating system was slower at **0.93×**.
ZeroDuck won all [16 complete lists](other-lists.csv), reaching a median
of **1.66×** and a total ratio of **1.70×**. Only three cleared 2×.

## What was checked

- Both the [one-shot launcher and prompt](cli.log) ran the 18 queries
  on the full inputs using `FROM t` and literal file lists. All 72
  answers matched the reference. The host launcher resolves the taxi
  paths to absolute paths. These checks are separate from the timings.
- [Five seeded runs](release-fixtures.json) each used 27 generated
  Parquet shards. Every run matched DuckDB on 236 statements and
  rejected 52 expected errors with no output. The fixed cases repeat.
  Each seed varies 104 generated filters. Cases include renamed and
  reordered fields, nullable groups, 64-bit endpoints, Snappy, plain
  and dictionary pages, and both data-page versions.
- [Execution traces](plan-trace.log) checked 800 predicates, duplicate
  file names, signed comparisons before distinct insertion, and worker
  selection on synthetic and real pages. All seven proved fragments
  were also executed on their 1,308 concrete cases in an independent
  ARM64 emulator. The [proof report](release-proofs.json) records the
  exact byte ranges, digests and negative controls.
- [The offline audit](../../../tests/sql/check_report.py) independently
  recalculates pairings, medians, complete-list order and the predecessor
  counts. Deliberately altered copies exercise its failure paths.

The measurements support **about twice DuckDB's speed on this selected
18-query mix when repeated after warmup**. A broader claim would require
different data and hardware. Further choices in the [plan](../../../PLAN.md)
prioritize general SQL semantics over tuning these same 18 calls.
