# Analytical SQL across a pinned worker pool

S20 needs two independent hosts. The local setup has one. Continue with
A01, A03, A05 and A06 on the same Linux workers, with Kubernetes and Iceberg
integration deferred. This opt-in path is separate from the fixed-shape
pool and the default command-line reader.

| Milestone | Tested here | Remaining boundary |
| --- | --- | --- |
| A01 | One ZeroLang binder and execution plan for a pinned schema, computed columns, filters and aggregates. | The scan has a fixed operator order. Joins and DISTINCT use the earlier reader. |
| A02 | DATE, scaled arithmetic, explicit casts, NULL logic and searched CASE passed Q1 and Q6. | 18 digits for scalar decimals, no timestamps or arbitrary functions. |
| A03 | Local and dedicated workers use the same exact and fallback masks, handle collisions and recheck every row. | The network result is from a local HTTPS mirror. Verify direct R2 and the no-pruning control with a scoped key. |
| A05 | One reservation covers the admitted slots. Test concurrent spill, exhaustion, corrupt input, stale replies, failed workers and cleanup. | A failed task aborts this query. Already issued GETs may finish. Memory needs deployment enforcement. |
| A06 | Four group keys, eight measures, NULL state, weighted averages, post-merge HAVING and bounded ranking with spill. Q1 passed both normal and forced-spill tests. | A worker's complete response still needs to fit 4 MiB. |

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

## What to try next

1. A09 starts with the next [TPC-H batch](../../ROADMAP.json). Combine
   two pinned tables locally on an integer key. Preserve duplicates and
   skip NULL keys. Charge the build table to a fixed memory limit and
   reject exhaustion before publishing a result. Verify Q12, including
   the exact query, reversed inputs and unrelated tables with uneven
   keys. Two-input remote placement and partition spill are separate work.
2. Carry bounded batches of partial groups across the worker connection.
   Exercise failure before the last batch, backpressure and rollback.
   Compare every group when spilling, retaining Q1 as a regression case.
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
