# Analytical SQL across a pinned worker pool

S20 needs two independent hosts. The local setup has one. Continue with
A01, A03, A05 and A06 on the same Linux workers, with Kubernetes and Iceberg
integration deferred. This opt-in path is separate from the fixed-shape
pool and the default command-line reader.

| Milestone | Tested here | Remaining boundary |
| --- | --- | --- |
| A01 | One ZeroLang binder and execution plan for a pinned schema, computed columns, filters and aggregates. | The scan has a fixed operator order. DISTINCT uses the earlier reader. |
| A02 | DATE, scaled arithmetic, explicit casts, NULL logic and searched CASE passed Q1 and Q6. | 18 digits for scalar decimals, no timestamps or arbitrary functions. |
| A03 | Local and dedicated workers use the same exact and fallback masks, handle collisions and recheck every row. Index publication and local scans support a subset of V1 Zstandard, Snappy and uncompressed pages. | The network result is from a local HTTPS mirror. Verify direct R2 and the no-pruning control with a scoped key. |
| A05 | One reservation covers the admitted slots. Test concurrent spill, exhaustion, corrupt input, stale replies, failed workers and cleanup. | A failed task aborts this query. Already issued GETs may finish. Memory needs deployment enforcement. |
| A06 | Four group keys, eight measures, NULL state, weighted averages, post-merge HAVING and bounded ranking with spill. Reuse local IDs for repeated names. Verify mismatched dictionaries across files, spills and independent mergers. | The wire still carries the original names and a worker's complete response must fit 4 MiB. |
| A09 | Local integer equijoin with two pins, duplicate-preserving matches and nullable payloads. | The build side must fit in memory. The analytical worker protocol still accepts one pin. |

## A03 and A06 text work

1. Keep compression a property of each Parquet chunk. Use the same
   native decoder for publication and execution. Check real PyArrow and
   DuckDB pages, mixed layouts, all-NULL data and malformed frames.
2. Compare identical ClickBench pages across two codecs, then compare
   untouched source files. Keep numeric and distinct-count controls in the
   [same experiment](../results/analytics/strings.md).
3. Carry compact references through grouping. Reconstruct each label
   before an ID can cross a process boundary. Compare every group against
   DuckDB after reversing dictionaries and forcing spill in both stages.
   Verify saturation, collision and representation changes independently.
4. Recheck the short text `IN` regression against three executor versions
   and DuckDB. Include a different set of literal lengths and an unaffected
   join. Reverse launch order and inspect the instructions per comparison
   independently of host timing. See the [two runs](../results/analytics/strings.md#checking-text-membership).
5. Keep the reply cap open. A future smaller wire format needs a bounded
   receiver dictionary and a measured reduction in actual reply bytes.
   Measure high-cardinality and PLAIN cases alongside the favorable ones.

## Acceptance checks

1. Bind a single SELECT against the pinned table, before any data request.
   Reuse one plan for the selector, worker and merger. Require type errors
   to fail even on empty inputs.
2. Use exact index keys to union eligible row groups in ordinal order.
   Include unindexed groups, check every predicate on real Parquet rows
   and compare complete answers with DuckDB. Try IN, signed comparisons,
   independent text predicates and mixed encodings.
3. Charge the entire scan, partial results, temporary runs and final output
   under one query budget. Check exhaustion without partial answers.
4. Accumulate multiple measures with nullable keys, merge spilled runs,
   test HAVING and ranking after the global fold. Compare all answers
   with DuckDB, including empty, skewed, all-NULL and reversed inputs.
5. Alternate the two engines in the same bounded pool. Report network
   bytes, object requests, temporary writes and correctness separately.
   Keep the old fixed-shape fast path as a regression control.

The target example is sales by region and product category with a
membership list, revenue filter, revenue total, average quantity,
post-merge threshold and global top ten. This is a single-table milestone.
Native query code uses manually authored ZeroLang hex. Host code manages
the immutable index, files, limits and transport. Benchmarks use a separate
DuckDB control. See the [reproduction commands and paired measurements](../results/analytics/README.md)
and [supported statements](../../engine/sql/analytics/README.md).

## Two-table acceptance checks

The [fixture](qa_join_fixtures.py) and [guest tests](qa_join_guest.py)
exercise both orders of the two relations, mixed integer widths, repeated
and missing keys, deliberate hash collisions, positive and negative
extremes, dates, nullable text, exact prices and conditional aggregates.
DuckDB runs the whole SQL against all six files independently. Check
full scans against indexed results, compare both orientations and force
both stages of grouping to spill. A join with an exhausted memory budget,
missing or repeated boundary marker, corrupted bytes or an unsafe OR
must not return a partial answer. Hold the [local study](qa_join_study.py)
to the same CPU, memory and storage limits for both engines. Re-run the
two single-table statements and two additional join variants.

The [local Q12 study](../results/analytics/local.md) used eight files
from each table. Both exact shipping totals and the alternate filters
are checked against full-file DuckDB answers. A 37 MiB row budget
sufficed for 1.5 million orders and a 36 MiB budget failed cleanly.
The worker pool still supports only the two single-table statements
from this three-query set.

## What to try next

1. A06 needs bounded batches of partial groups across the worker
   connection. Exercise failure before the last batch, backpressure and
   rollback. Compare every group when spilling, retaining Q1 as a
   regression case. A 4 MiB response divided into 64 KiB batches
   requires 64 batches before any framing overhead.
2. A09 still needs a partitioned join when the smaller projected table
   exceeds 64 MiB. Measure skew and spilled bytes separately from group
   spill, and preserve duplicates across partitions. On a remote reader,
   count every repeated download and pin both input versions for retries.
   Compare the cost of copying the smaller side to each worker with
   partitioning both sides. Before routing, consider filters safe on
   unmatched rows. The [Q12 estimate](../results/analytics/local.md#why-filtering-before-the-join-is-promising)
   drops from over six million lookups to 30,988. Count the CPU and
   network effect separately. A local lookup saves no transfer bytes.
3. Compare row groups and page postings for selective and scattered keys.
   Account for index bytes, requests, update effort and latency. A
   reduction in Parquet bytes alone cannot predict a faster query.
   Retest on R2 when the dedicated credentials are available.

S20 still needs a second host with independent shutdown and network paths.
Kubernetes manages deployment size. Keep the existing admission and
drain results scoped to the older pool until the new path is integrated.

For package or catalog changes, include `scatter-report scatter-controls`
in the focused checks. Both audit the original worker manifest. The ZQA1
root validator lives with its own format to keep that package reproducible.
