# Can a reader trust the index through a rewrite?

These five phases are the correctness work for the
[bounded TPC-H plan](TPCH-PB-PLAN.md#m4-check-changing-snapshots).
Extend each pinned-snapshot check to the set of eight table versions a query
opens. Completing the validation phases alone establishes no physical capacity.

[Current protocol](INDEX-PROTOCOL.md) · [Measurements](benchmarks/results/census/PROTOCOL.md) · [TLA+ pilot](verification/retirement/README.md) · [Scale limits](INDEX-SCALE.md)

**Goal.** Every successful query must return the same answer as a full
scan of the exact Iceberg snapshot the reader chose. During a rewrite a
reader can stay on an older snapshot. It must never mix two versions.
An error or a capacity refusal is a separate outcome from an empty result.

This plan covers the experimental integer index. The default ZeroDuck CLI
reads local Parquet. The opt-in `--r2-pin` path reads a previously
verified snapshot. The [study adapter](benchmarks/census/STUDY.md) runs
against a fixed Iceberg v2 schema. It rejects snapshots that require delete
files. The larger distributed system remains a research proposal.

**Pinned streaming check.** [The R2 reader](benchmarks/remote_stream/README.md)
exercises one immutable version end to end. It checks complete source
coverage, the writer's scratch digest, ordered page readback, per-range
integrity and file acknowledgements. Independent SQL comparisons cover
the real table and generated mixed-coverage files. Negative cases include
an old identity, a lost late page, damaged bytes and transfer exhaustion.
[Local instruction proofs](verification/README.md#remote-streaming-and-pin-checks)
do not resolve publisher races or reader retirement. Reuse this protocol
in the version-history and fault tests below.

## Status and priorities

| Phase | Current evidence | Next deliverable | Estimated effort |
| --- | --- | --- | --- |
| 1. Independent answers | Fixed snapshots and a full [membership audit](benchmarks/results/census/creation-audit.json) | Generated version histories and a reproducible SQL comparison | 2–4 days |
| 2. Protocol model | [Retirement pilot](verification/retirement/README.md) complete, plus [local proofs](verification/README.md#publication-protocol-model) | Check competing writers, recovery and pins together | 2–4 days |
| 3. Implementation traces | Two model failures reproduced on the adapter | Validate real histories against the model and replay failures | 3–5 days |
| 4. Process and host failures | Two reader VMs share a host | Independent hosts, process restarts and delayed operations | 2–5 days after hosts exist |
| 5. Shadow reads | No production evidence | Independently check a sample of representative queries | 1–2 days to instrument, then a workload cycle |

Estimates are for one engineer familiar with the harness. They exclude
building a production catalog, leases and remote cleanup. Start 1 and 2
independently. Use both in 3. Keep live deletion disabled. Evaluate progress
by missing matches, mixed versions, explicit refusals, recovery time and
network cost. Preserve the existing read checks. A speedup ratio is not a
condition for correctness.

## Evidence already available

- [x] Independently decode the original 107 files. All 76,180,216
  key and row group decisions agreed across 1,781,883,877 rows.
- [x] Run [214 tests](benchmarks/results/census/PROTOCOL.md#1-correct-publication)
  across 29 suites, including corrupt metadata, competing commits, a
  stalled request, incomplete coverage and capacity boundaries.
- [x] Check [13 writer](benchmarks/results/census/index_creation.json)
  and [10 reader](benchmarks/results/census/index_protocol.json)
  instruction contracts. Those proofs assume valid inputs and memory
  bounds. Separate models check publication, catalog responses, lineage,
  membership, manifests and region reuse.
- [x] Run nine [TLC configurations](verification/retirement/model.json)
  and [16 local replays](verification/retirement/replay-results.jsonl).
  A stale deletion can invalidate a newly published reference. Both
  layouts reproduced the failure with the same names. Using fresh physical
  names survived both schedules. This is an offline experiment.

## 1. Generate independent answers

- [ ] Generate a tiny table with unique row identities. Keep the logical
  rows for each snapshot independently of the index. Record three seeds
  for the dataset, operations and scheduling. Shrink a failure to the
  fewest operations and save it with the expected rows.
- [ ] Generate append, remove, compact, reorder, reintroduce identical
  content, duplicate notification, skipped notification and restart.
  Keep readers on both old and new versions. Include missing keys, skew,
  signed boundaries, repeated values, nulls in supported layouts, mixed
  dictionary and plain pages, and one unit below, at and above each limit.
- [ ] Read the committed inventory through an independent metadata path.
  Run DuckDB and ZeroDuck with and without the shared index. Include the
  native selector where supported. The full-scan reference must never
  consume a file list, bitmap or projected footer from either indexed path.
- [ ] Check the selected physical file identities and row groups before SQL.
  Then compare rows with multiplicity, counts, sums, NULLs and expected
  errors. Decode row identities independently where SQL exposes only
  aggregates. A duplicate and an omission can leave a sum unchanged.

**Exit check.** Every successful answer agrees with the independently
pinned reference. Dropping one true hit, substituting a group with equal
totals or converting a refusal to zero must make the test fail. Save the
seeds, minimal history, fixture and engine versions for every discrepancy.

## 2. Model publication and retirement together

- [ ] Extend the [finite TLA+ model](verification/retirement/Retirement.tla)
  to two publishers, two readers and at least three table versions.
  Separate catalog commit, writer claim, seal, visible root and acknowledgement.
  Permit duplicate requests, lost replies, takeover, stale plans and restarts.
- [ ] Check safety. Every visible root belongs to the winning term, every
  referenced piece exists for its generation, and old pins remain usable.
  Readers include every unverified live group and exclude retired data.
- [ ] Check progress separately. Once changes stop, assuming service
  returns, recovery runs and the job fits the budgets, the latest stable
  version eventually becomes usable. Withhold recovery to demonstrate
  the expected stall. Record assumptions and bounds for each configuration.
- [ ] Test retirement of a physical name while the same bytes return.
  Give retirement and the writer one durable ordering decision.
  Model paused readers, lease expiry, rejected renewals, sealed but
  uninstalled candidates and deletion retries spanning a restart.

**Exit check.** Archive model, configuration, tool version, counts and
counterexamples. Demonstrate that concurrent old readers, stale writers
and delayed replies are reachable. Removing each guard should produce
the intended failure. A finite search cannot certify the implementation.

## 3. Connect the model to execution

- [ ] Record operation IDs, process and boot IDs, snapshot and parent,
  writer term, object generation, candidate, root, pin and outcome.
  Distinguish the durable effect from acknowledgement. Preserve causal
  order and client order. A timeout leaves a write's outcome uncertain.
- [ ] Insert deterministic barriers around conditional writes, reads of
  the root, range delivery and pin changes. Exercise reordering, timeouts,
  pauses, stale caches and cancellation. Replay model counterexamples
  against the adapter. Feed captured histories back into the model.
- [ ] Validate single-object operations against a sequential contract.
  Independently verify multi-object snapshot invariants and group coverage.
  An incomplete event stream requires investigation.

**Exit check.** A saved history must reproduce the same versions and
outcomes. Deliberately ignoring a pin, serving a stale candidate, losing
a required range or using a retired name must be detected. Compare the
actual requested ranges with the intended logical coverage while allowing
coalescing and retries.

## 4. Repeat across process and machine boundaries

- [ ] Use disposable data, isolated credentials and a separate test namespace.
  Start with local process restarts. Repeat on independent hosts with cold
  caches, a publisher and two readers. Stop a writer before and after each
  durable step, delay replies, then restart with only durable state.
- [ ] Keep one reader on the original version while a second opens the
  replacement. Require a fresh process to recover a sealed result after
  losing its publisher. Check both against phase 1.
- [ ] Record lag, bytes, requests, refusals, unreachable bytes and recovery
  time. Compare warm repeats and first reads against the [existing
  checks](benchmarks/census/STUDY.md#offline-checks).

**Exit check.** No successful read mixes snapshots or drops a match.
Recovery after a committed operation must not require the lost machine.
An uncertain outcome cannot authorize a second append. Validate physical
retirement only against controlled disposable fixtures.

## 5. Check a representative workload

- [ ] Shadow a budgeted sample with independent scans of the same pins.
  Include rare and common keys, old snapshots, warm and cold readers,
  clustered and scattered changes, and queries issued during publication.
- [ ] Report sample coverage, mismatches, timeouts, rejections, backlog,
  object growth and network traffic by workload shape. Preserve a replay
  for each difference. Keep private rows and operational identifiers local.

**Exit check.** Investigate every discrepancy. Publish the sample size,
workload distribution and observation period alongside results. Report
availability and freshness separately from answer correctness.

## Decision on remote deletion

The [retirement rehearsal](benchmarks/census/ice_retention.py) uses a local
registry and assumes a quiet writer through physical removal. It cannot
authorize an R2 deletion. Before enabling any collector, demonstrate
durable pin and draft protection, safe recovery of ambiguous operations,
a rule preventing reuse of retired physical names, and coordination with
Iceberg's retention of the underlying files. A grace interval alone does
not provide these guarantees. The [worked example](verification/retirement/README.md)
includes both counterexamples and the cost of the fresh-name control.

## Useful precedents

- [DuckDB's concurrent query checks](https://github.com/duckdb/duckdb/blob/963fdefcd1046f08835a685cf7ededad2c471994/test/sql/tpch/tpch_partial_scheduling.test_slow#L13-L26) and [DuckLake's concurrent flush](https://github.com/duckdb/ducklake/blob/500970c4b5d2c3941be7a18f19efc6753e6f400f/test/sql/quack/flush_between_scan_reads.test#L33-L55)
- [DataFusion's pruning comparisons](https://github.com/apache/datafusion/blob/32a77821c72fc4d08b56607c403c78f15dd99184/datafusion/core/tests/parquet/string_in_list_pruning.rs#L352-L384), [I/O traces](https://github.com/apache/datafusion/blob/32a77821c72fc4d08b56607c403c78f15dd99184/datafusion/core/tests/parquet/io/row_group_pruning_io.rs#L67-L123) and [reproducible test seeds](https://github.com/apache/datafusion/blob/32a77821c72fc4d08b56607c403c78f15dd99184/test-utils/src/fuzz.rs#L15-L45)
- [FoundationDB simulation](https://apple.github.io/foundationdb/testing.html), [MongoDB conformance checks](https://www.mongodb.com/company/blog/engineering/conformance-checking-at-mongodb-testing-our-code-matches-our-tla-specs) and [Porcupine history checking](https://github.com/anishathalye/porcupine)
