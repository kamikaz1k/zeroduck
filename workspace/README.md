# ZeroDuck working area

[Current tasks](../ROADMAP.json) · [Open the dashboard](../benchmarks/movielens/README.md#review-gaps-and-next-steps) · [Last recorded run](record.json) · [Test recipes](suites.py) · [Proof evidence](../verification/README.md)

**A01, A02, A03, A05, A06 and A09.** [Indexed analytical SQL](../engine/sql/analytics/README.md)
adds a separate schema-bound path. One plan drives local reads and a fixed
pool of dedicated readers. See the [matched measurements and limitations](../benchmarks/results/analytics/README.md).
The [two-pin inner join](../engine/sql/analytics/README.md#local-inner-join) runs locally.
Use `analytics-layout` for native images, `analytics` for 41 instruction
fragments, `analytics-keys` for guarded key operations, `analytics-guest`
for V1 codecs, key saturation, typed results, index and endpoint errors
and `analytics-report` for the paired runs and dashboard. This path
still needs live R2 validation. S20 needs two independent machines.

**Local execution.** [`bin/zeroduck`](../engine/sql/native/README.md) is the
standalone Linux ARM64 CLI. Use `native-argv` for the SQL handoff and
`native-cli` for isolated guest execution and compatibility. `layout`
checks every change to the pinned raw image. `native-overflow` injects
races and I/O faults. `native-spill` proves 17 local arithmetic fragments.
The CLI entry and whole-reader behavior are outside those contracts.

**A07, A15 and A18.** Use `native-boundaries` for reduced partition
capacities and competing grants, `native-plans` for long lists, joins and
counted file inputs, and `indexed-plans` for wide active inputs, result
frames and repeated merge passes. The [three-engine evidence](../benchmarks/results/partitioned/README.md)
keeps startup, local writes and processor use separate.

**A07, A14 and A16.** The [direct SQL engine](../engine/sql/external/README.md)
spills exact counts and byte groups. `external-paths` covers sorts, partial
I/O and failure precedence. `external-sql` checks instruction fragments,
`model-external` checks abstract merge rules and `external-boundaries`
executes the physical 61-case matrix and pressure controls. The
[measured comparisons](../benchmarks/results/external/README.md) are
replayed offline. Large optional physical timings stay out of the full suite.

**A08, A09 and A16.** The [previous direct SQL reader](../engine/sql/adaptive/README.md)
can spill an integer grouped count and process aggregate joins in
windows. `adaptive-paths` traces strategy selection and failure cases.
`adaptive` and `model-adaptive` check instruction slices and an abstract
window model. `adaptive-boundaries` runs the [native tests](../tests/sql/adaptive_guest.py)
against independent answers, DuckDB and, when available offline, Iceblood.
`adaptive-report` rechecks [saved performance](../benchmarks/results/adaptive/README.md)
on all three engines. Query scratch uses only the guest's local disk.

**A04 and V04.** The [earlier local join reader](../benchmarks/results/sparse/README.md)
shares sparse lookups and reduces by result group when safe. `join-transforms`
runs both local readers and DuckDB on 180 equivalent queries plus four key
limits. It also runs Iceblood when the pinned archive is present. `single-node`
replays the four-CPU timings, models the hash probes and checks the dashboard.

**Single-node tracking.** The [benchmark explorer](https://kamikaz1k.github.io/zeroduck/benchmarks.html)
tracks ZeroDuck, DuckDB and Iceblood separately on [GitHub ARM64](../benchmarks/results/hosted/README.md)
and [Apple Silicon](../benchmarks/results/single_node/README.md). Follow the
[cloud runbook](../benchmarks/hosted/README.md) to add a reviewed recording.
Use `single-node` to replay the saved evidence without the large data files.
The [run instructions](../benchmarks/single_node/README.md) cover new
recordings, cold page checks, first answers and the shell control.

**Single-node text work.** The [reader comparison](../benchmarks/results/analytics/strings.md)
keeps the three-million-row original ClickBench sample apart from the
two-million-row codec experiment. `text-copy` and `text-offsets` exercise the
changed instructions directly. Use `text-plans`, `text-capabilities`,
`text-sql-fuzz`, `text-join-fuzz` and `text-join-codec` for the SQL interface.
The offline `analytics-report` checks the raw timings and comparison controls.

**Earlier pool work.** [S19](../benchmarks/results/platforms/reducers.md)
uses the same four workers for reading and merging. The
[S01 and S02 publisher](../benchmarks/results/platforms/iceberg.md)
streams Iceberg manifests, updates affected pages and issues an immutable
pin. [S18](../benchmarks/results/platforms/relations.md) uses one or two
pins for integer joins, exact distinct counts and ordering. The
[staged pool](../benchmarks/results/platforms/rounds.md) keeps the
task window bounded and supports ranked join counts. All 344 timed and
fault-injected answers matched across 92 cases. The largest local query
used 102,425 tasks over 409,700 different two-row Parquet files.
The [optional disk path](../benchmarks/results/platforms/spill.md) adds a
3,776-byte sorted merge executable and 64 KiB reply streaming to this pool.
Retained run bytes and final result bytes remain bounded separately.

**S20, S17 and S12.** The [membership protocol](../benchmarks/platforms/MEMBERSHIP.md)
admits readers at scheduling boundaries, waits for release before shutdown
and can pace requests across all slots. Kubernetes controls the worker
count. Use `capacity-protocol` for admission, partial-result lifetime,
range packing and the optional single-reader replay path. The bounded
[retirement model](../verification/scatter/README.md#reader-retirement)
checks two process identities at one address and two pinned owners. The
`capacity-report` check audits the paired trials and dashboard, then
verifies that edited results, missing readers and unequal limits fail.
The [six local experiments](../benchmarks/results/platforms/capacity.md)
checked 634 answers on one host with matched limits. The Mac reported
elevated memory pressure at 545 starts. All passed the additional load,
swap and disk checks. Repeat small timing differences on a dedicated host.

The [S14, S12 and S17
study](../benchmarks/results/platforms/compute.md) covers a local HTTPS
replica of the original 45 CELLxGENE files, fixed network limits,
recovery during Iceberg rewrites and concurrent requests. Direct private
R2 verification still needs a scoped read-only key.
The [compute priorities](../TPCH-PB-PLAN.md#compute-priorities) separate
using available workers (S17) from starting and draining them (S20).
The [local runtime tests](../benchmarks/results/platforms/README.md)
cover direct signed reads from an emulated store, two logical worker nodes,
S12 disk recovery, S15 bursts, S16 node loss and S17 shared scheduling.
The [earlier single-merger baseline](../benchmarks/results/platforms/README.md#s19-equal-resource-limits)
applies the same container and SQL spill limits to both engines.
The separate [real R2 tests](../benchmarks/results/elastic/README.md)
used a Mac relay. Independent host failure remains unverified. Managed
Lambda and EKS tests are deferred.

## Start here

From the repository root, use Python 3.11+ with assertions enabled. These commands use the standard library, local files and saved evidence.

```sh
python3 workspace/check.py status
python3 workspace/check.py history
python3 workspace/check.py list
python3 workspace/check.py audit
```

- **Status** compares the recorded file fingerprints with this checkout and checks rebuilt binaries when present. It also reports later local failures. A missing record, changed inputs, incomplete latest run or unresolved failure returns nonzero. A clean status describes the selected inputs only.
- **History** shows the individual attempts, unfinished work and the reasons for failures. The short name after each date identifies a private run directory. Read this alongside the latest recorded success.
- **List** prints each check name, scope and command. Run one with `python3 workspace/check.py NAME`. The runner expands dependencies, sets the test environment and chooses a unique output directory.
- **Audit** checks the saved SQL, TPC-H, spill and R2 evidence, proof conditions, SQL capability generator and dashboard. It runs negative controls against the reporting code. It makes no new performance measurements.
- **Record** only changes on an explicit `python3 workspace/check.py full --record`. It includes the base revision and local edit flag, selected input digests, environment, commands, outcomes, binary hashes and scope. The runner checks inputs before and after, compares fresh evidence to archived references, and refuses to replace the record on a difference or skipped test. The dashboard's **Checks** tab shows this dated record. A partial rerun stays local.

## Choosing checks

During iteration pass one or more names to `python3 workspace/check.py`.
The runner uses the registered order and runs each shared prerequisite once.
Select the behavior at risk and expand coverage when a change crosses a
boundary. These examples are starting points.

| Change | Checks to combine |
|---|---|
| Plan or dashboard | `roadmap` and the report checks for each displayed measurement |
| [SQL test dispatch](../tests/sql/CONFORMANCE.md) | `sql-conformance` checks Linux ARM64 and x86-64 selection with synthetic headers. Actual reader tests and proofs still cover the ARM64 builds. |
| Schema-bound analytical SQL | `analytics-layout analytics-keys analytics analytics-guest analytics-report pool-protocol scatter-report scatter-controls` |
| Standalone CLI and adapter | `native-argv native-cli external-boundaries single-node` |
| Incremental local spill | `native-overflow native-spill native-boundaries partitioned-report` |
| Long lists, projections, active columns and join conditions | `native-plans indexed-plans analytics-keys analytics-capacity` |
| Direct SQL with distinct spill | `external-plans external-hash external-paths external-sql model-external external-capabilities external-sql-fuzz external-join-fuzz external-join-codec external-boundaries external-report external-audit-tests` |
| Previous direct counts and joins | `adaptive-plans adaptive-hash adaptive-paths adaptive model-adaptive adaptive-capabilities adaptive-sql-fuzz adaptive-join-fuzz adaptive-join-codec adaptive-boundaries adaptive-report` |
| Historical SQL joins | `sparse-hash sparse sparse-join-plans sparse-join-range sparse-join-attributes sparse-join-worker sparse-capabilities sparse-sql-fuzz sparse-join-fuzz sparse-join-codec join-transforms single-node` |
| Direct SQL text and compression | `text-copy text-offsets text-plans text-capabilities text-sql-fuzz text-join-fuzz text-join-codec analytics-report` |
| Worker selection, admission or limits | `pool-protocol pool-sharing pool-budget` |
| Live reader changes, projected batch sizes or reader replay | `capacity-protocol capacity-model capacity-report rounds-protocol peer-guest` |
| Worker evidence or traffic accounting | `pool-report pool-budget-report pool-controls` |
| Recovery and lost replies | `pool-budget ledger-model confirmation-model recovery-model` |
| Scatter/gather execution and range delivery | `scatter-guest remote-protocol remote-physical` |
| Distributed reducers and SQL | `peer-protocol peer-report relation-report peer-guest exchange relations exchange-model` |
| Multi-batch execution and lost worker state | `rounds-protocol rounds-model rounds-report pool-protocol peer-guest` |
| Linux benchmark volume, generation, mirror imports or setup receipts | `mirror-storage mirror-generation rounds-protocol spill-protocol` |
| Large reducer state and verified result delivery | `spill-protocol spill-report disk-merge rounds-protocol peer-guest` |
| Iceberg inventory and publishing | `ice-publication ice-report index-tests` plus the models for the changed protocol |
| Saved benchmark results spanning several readers | `audit` |

For example, `python3 workspace/check.py pool-sharing pool-budget` runs
just those two checks. Use `list` to find the corresponding proof or
guest check when changing an implementation. The runner records the scope in
the local history. A focused run cannot update the portable record.

Before handing back an implementation for the next assignment, finish
editing, run `.venv/bin/python -B workspace/check.py full --record`, then
`python3 workspace/check.py status`. Investigate any failure with a focused
replay before repeating the full suite. Preserve the original failure.
This workflow uses the existing local guest and saved network observations.
It makes no live R2 requests.

Use `--fail-fast` to stop on the first failure or blocked check when
investigating a recurring problem. The first 31 December Q12 attempt
spent 130 seconds reaching the initial timeout and another 676 seconds
on the remaining checks. An early stop leaves the run incomplete, keeps
the failure and the full check count in `history`, and preserves the
previous record. A passing `full --record --fail-fast` runs every check
with the same evidence requirements. Omit the flag to collect all failures.

## Which program ran?

| Path | Implementation | Scope |
|---|---|---|
| `--analytics` on a ZQA1 pin | [SQL contract](../engine/sql/analytics/README.md) · [Transport](../benchmarks/analytics/qa_driver.py) · [Paired trials](../benchmarks/results/analytics/README.md) | Three ARM64 programs bind one pinned schema, union postings and scan or merge typed groups. Four dedicated readers and one coordinator on the local HTTPS mirror. The query uses direct replies and temporary local scratch. |
| Worker pool with `--reducers 2` or `--reducers 4` | [Exchange](../engine/sql/exchange/README.md) · [Transport](../benchmarks/platforms/exchange_driver.py) · [Relational driver](../benchmarks/platforms/relation_driver.py) | Four dedicated ARM64 slots. The 1,712-byte router partitions grouped counts. `--distributed-sql` adds the 4,656-byte binder and operator with a 60,816-byte ordered gatherer. The coordinator validates and merges complete results. |
| `advance.py` | [Writer and checkpoint](../benchmarks/remote_stream/README.md#publish-an-iceberg-change) | One writer follows an Iceberg v2 parent chain. PyIceberg reads metadata, SQLite holds writer state and native builders produce row-group coverage. Existing readers can retain a prior pin. |
| `--worker-pool CONFIG --pin FILE` | [Guide](../benchmarks/platforms/README.md) · [Handler](../benchmarks/platforms/remote_worker.py) · [Scheduler](../benchmarks/platforms/sizing.py) · [Shared capacity](../benchmarks/platforms/shared.py) | Direct signed Parquet GETs with a compressed reply. The coordinator reads the index. Python manages transport and scheduling. Linux ARM64 ZeroLang executes SQL. Up to four slots by default, auto by request. Optional local disk uses fixed readers. |
| `--local-pin` | [Local planner, 60,352-byte worker and 60,736-byte gatherer](../engine/sql/scatter) | One prepared local ZDR1 directory. Feature equality, scalar count and sum or grouped count. [Python scheduler](../benchmarks/scatter/coordinator.py) dispatches opaque tasks. The coordinator must survive the query. |
| `--r2-pin --readers N` | [Isolated workers](../benchmarks/elastic/README.md) · [Coordinator](../benchmarks/elastic/query_job.py) · [GET-only binding](../benchmarks/elastic/read.mjs) | Same aggregate subset. Local pipes carry assignments and counts. Workers can retry. Rerun after coordinator loss. |
| `--checkpoint-dir NEW_DIR` or `--resume-job DIR` | [Local storage](../benchmarks/elastic/attached.py) · [Checkpoint protocol](../benchmarks/elastic/journal.py) | Same read-only requests, optional process restart using one trusted disk. The separate legacy `--r2-checkpoints` experiment persists jobs and replies in R2. Both require retained inputs and explicit cleanup. |
| Worker-pool `--checkpoint-dir NEW_DIR --restart-limit N` | [Supervisor](../benchmarks/platforms/supervise.py) · [User guide](../benchmarks/platforms/README.md#recovery-on-the-same-disk) | Optional native Linux ARM64 child restart after SIGKILL, one to three replacements. Charges both index and data across attempts. Manual worker-pool reopen uses `--resume DIR`. |
| `bin/zeroduck -q SQL FILE...` | [Native arguments](../engine/sql/native/README.md) → [SQL](../engine/sql/README.md) | Default local CLI, 85,976 bytes including the same SQL logic as the 85,056-byte `external` control. Filtered aggregates, exact distinct, ranking and restricted integer inner joins. See [28 capability rows](../engine/sql/CAPABILITIES.md). |
| `./zeroduck` | [Adapter](../zeroduck) → [reader selection](../table) | Prompt, samples, Docker, archived builds and separate execution modes. Ordinary local SQL uses the same standalone executable by default. |
| `--files-from` | [Counted list and spill](../engine/sql/stream/README.md), 60,208 bytes | One file at a time. Scalar integer aggregates or one signed key and grouped `COUNT(*)`. Merge counts before ranking. |
| `--r2-pin` | [Range planner and reader](../engine/sql/remote/README.md), 62,192 and 60,288 bytes | One immutable prepared snapshot. ZeroLang binds SQL, selects ranges, decodes, aggregates and spills. [Python transport](../benchmarks/remote_stream/query.py) walks the trees, downloads, checks integrity and hands off files. One reader owns the aggregate. |
| Index creation | [Packed code](../engine/index/README.md) · [Iceberg adapter](../benchmarks/census/STUDY.md) · [Page publication](../benchmarks/remote_stream/README.md#what-a-reader-receives) | Build key → candidate row-group mappings. Publish immutable coverage for a pinned version. Unknown coverage requires a scan or a refusal. Recheck the SQL predicate. |
| Historical controls | [Sizes](../benchmarks/results/sizes/README.md) · [joins](../benchmarks/results/sql-compact/README.md) | The 57,008-byte single-table image is a separate control. `ZERODUCK_SQL_READER` also selects `adaptive`, `sparse`, `text`, `shared`, `buffered`, `decoder` or `baseline`. The default is `external`. Compare hashes even when lengths agree. |

The [memory map](../engine/MEMORY.md) and [layout checks](../tests/layout.sh) cover static regions and selected branches. Use trusted Parquet inputs. An assertion about a particular layout, query or benchmark applies only to that build and workload.

## Budgets and scale

Start with the [capacity register](../benchmarks/analytics/CAPACITY.md)
when a query fails at a particular data size. `analytics-capacity` checks
the three-engine receipts, response hashes, resource bounds and the
list of explicit refusals. The new matrix is local. It does not measure
remote query latency or production memory enforcement.

| Stage | Default or format limit | Authority |
|---|---|---|
| ZQA1 indexed SQL | 65,535 SQL bytes, 32,768 slots each for fields, outputs, predicates and literals, 1 MiB scalar instructions. By default up to four workers, 256 MiB and 32 descriptors per slot including the coordinator, 160 MiB total scratch, 512 MiB exchange. Large replies use 64 KiB batches or one wider record. | [Reader](../engine/sql/analytics/README.md#limits-and-failure-behavior) · [Admission](../benchmarks/analytics/qa_driver.py) |
| ZQA1 physical inputs | Publisher splits files at 98 MB, masks at 64 groups and verified conversions at scan limits. Ordinary tasks have up to 16 groups and 12 MiB selected. Single rows can stream in ranges of up to 8 MiB within a shared 73 MiB input and vector arena. | [Publisher](../benchmarks/analytics/qa_publish.py) · [Read grants](../benchmarks/analytics/qa_index.py) |
| Dedicated SQL peers with `--peer-disk-mib` | 192–3,072 MiB per process on a private local disk. Up to 511.75 MiB per retained generation per reducer across both sides. Up to 512 MiB client output, 64 MiB by default. No durable checkpoints or object writes. | [Configuration](../engine/sql/exchange/README.md#using-a-private-disk-for-a-large-number-of-keys) · [Metered comparison](../benchmarks/results/platforms/spill.md) |
| Dedicated reducer pool by default | 256 tasks per stage by default (1,024 maximum per stage), 32 MiB of retained pieces per reader, 24 MiB per reducer reply, a separate 24 MiB per reducer input spool for S18, 64 MiB final input and 512 MiB of exchange reservations. The measured Linux containers each had one CPU, 256 MiB RAM and a 48 MiB SQL spill limit. | [Limits](../benchmarks/platforms/route_wire.py) · [two-input accounting](../benchmarks/platforms/relation_driver.py) |
| Streaming publisher | Up to 4,096 parent steps, 16 MiB per decoded Avro block and 65,536 records per block. Each SQLite database defaults to 8 GiB. Check 28 GiB of free disk during publication. Catalog metadata still resides in memory. | [Limits](../benchmarks/remote_stream/writer_limits.py) · [manifest reader](../benchmarks/remote_stream/stream_ice.py) · [checkpoint](../benchmarks/remote_stream/ice_writer.py) |
| Direct workers | Up to 16 slots per pool. 3,000,000 bytes per request, 5,900,000 per reply, 320 MiB local reservation per worker. Default 256 MiB of assigned ranges in flight per query. | [CLI](../benchmarks/platforms/pool_cli.py) · [budgets](../benchmarks/platforms/README.md#how-the-scheduler-works) |
| Local workers | Two readers, four occurrences per task and two attempts. At most twice the reader count in flight. Each process gets its own 8,192-key and 256 MiB spill allowance. | [Limits](../benchmarks/scatter/scatter_limits.py) · [admission](../benchmarks/scatter/README.md#bounded-execution) |
| Local result transfer | 32 MiB per attempt and 512 MiB cumulative accepted state. Logical staging defaults to 8,192 MiB divided by the reader count. | [Worker](../benchmarks/scatter/worker.py) · [memory map](../engine/MEMORY.md#local-scatter-and-gather) |
| Isolated R2 workers | Default 2 of at most 4 VMs, 2 files per task, 3 attempts. Default 4,096 MiB of data, 48 MiB scratch per process, 8 MiB per partial, 512 MiB accepted, 32 MiB checkpoint log and 64 MiB of CSV. | [CLI](../benchmarks/elastic/command.py) · [request budgets](../benchmarks/elastic/objects.py) · [guest admission](../benchmarks/elastic/fleet.py) |
| Earlier Iceberg compatibility capture | 4,096 files per capture. The smaller of the 65,536-file directory budget and 4,096-file fetch budget wins. | [Budget](../benchmarks/census/ice_limits.py) · [inventory](../benchmarks/census/ice_parts.py) |
| Remote physical layout | At most 64 row groups per file, 65,535 footer bytes, 8 MiB per group range and 98,000,000 bytes per projected file. | [Page format](../benchmarks/remote_stream/r2_pages.py) |
| Reader working set | 8 files per frame by default, up to 64. Two projected file slots, six download workers and eight cached pages of up to 256 KiB. | [Options and queue](../benchmarks/remote_stream/query.py) · [wire protocol](../benchmarks/remote_stream/runtime.py) |
| Direct SQL | Resident integer groups hold 131,072 non-NULL keys. `--spill-rows` starts eligible DISTINCT or byte grouping directly in runs of 1 to 1,048,576. `--scratch-mib` defaults to 256. `--max-replays` defaults to unrestricted. Set either to zero to prohibit that operation. | [Direct SQL budgets](../engine/sql/external/README.md) |
| Streaming groups | `--groups-in-memory` defaults to 131,072 local or 8,192 remote non-NULL keys. `--scratch-mib` defaults to 256. Zero forbids spill. | [Spill contract](../engine/sql/stream/README.md#limits-and-reporting) |
| Cumulative remote query | `--reads` 65,536 and `--data-mib` 8,192. `--index-gets` 16,384 and `--index-mib` 256. `--result-mib` 256. Reaching either bound can prevent completion. | [CLI](../zeroduck) · [remote adapter](../benchmarks/remote_stream/cli.py) |

A key budget does not cap process RSS. Time, transfer volume, output and temporary storage can grow. A refused query has no answer. A successful empty query does.

**Disk pressure.** The Apple VM has a sparse root disk. Its free space can
overstate what macOS can supply. Check `df -h .` on the Mac and
`container exec zerolang-parquet df -h /inputs /tmp /store` before a
large campaign. [The scatter benchmark guard](../benchmarks/scatter/space.py)
checks the host through `/inputs` before staging and before each trial.
It keeps 24 GiB of headroom beyond estimated writes by default. This
check covers the two local scatter timing drivers. The isolated R2 harness
checks the Mac before launch and each wave with an extra 4 GiB allowance,
requiring at least 28 GiB free by default. It cannot reserve blocks
against other processes. See the [runbook](../benchmarks/scatter/README.md#disk-space).

**Keep three trials separate.** The [R2 results](../benchmarks/results/remote_stream/README.md) cover a real 3,603,055,378-byte CELLxGENE snapshot of 45 files, an independent 4,097-object fixture that bypassed Iceberg capture, and a 1,953,125-file model using 39 small source files. The last models a petabyte's file count. It never read a physical petabyte.

**TPC-H coverage.** The [64-bit part-key study](../benchmarks/results/tpch/README.md) measures indexed lookups. The [analytical pool](../benchmarks/results/analytics/lineitem.md) verified Q1 and Q6 at SF1 using all 6,001,215 line items in a different eight-file layout. The [single-CPU study](../benchmarks/results/analytics/local.md) verified both queries and Q12 with 1.5 million orders. Its lookup must fit in memory. DuckDB separately checked [all 22 references](../benchmarks/results/tpch/sf1-reference.json).

## What counts as evidence?

| Claim | How to verify it | Boundary |
|---|---|---|
| R2 delivery and replay | [Read-only and earlier checkpoint timings](../benchmarks/results/elastic/README.md) · [recovery model](../verification/scatter/README.md#recovery-model) · [negative controls](../benchmarks/elastic/test_audit.py) | One Mac. Direct replies, optional attached disk, manual restart and a retained pin. Local checkpoints cap payloads at 1 GiB per job and leave 1 GiB free on their volume. The 200-state model assumes atomic conditional writes. The relay and storage implementation have no whole-system proof. |
| Local delivery | [S13 protocol checks](../verification/scatter/README.md) · [86 completed trials](../benchmarks/results/scatter/README.md) · [26 isolated invocations](../benchmarks/results/scatter/isolation.json) | TLA+ explored 604 states at three tasks, two live slots and two attempts. Five retries in 185 generated comparisons at 1–16 readers. One direct control interrupted. No cloud, durable recovery or general distributed SQL claim. |
| Code layout and identity | `build` packs readers, checks [negative layouts](../tests/sql/layout.sh), verifies digests and matches instruction slices. | ELF describes the Linux executable. A valid memory map alone says nothing about SQL results. |
| Local instruction properties | `proofs` runs the [thirteen contract sets](suites.py) and the abstract models. [Proof inventory](../verification/README.md) links to premises, concrete examples and saved receipts. | Z3 discharged 39 writer conditions. Bitwuzla checked the 37 eligible ones. `emit-posting-key` and `mark-membership` each have one Z3-only condition. The peer router and earlier SQL operators add fourteen local properties with two negative controls. The analytical path adds 68 conditions across 34 fragments and one deliberate mask error. |
| Whole-reader verification | [Reader investigation](../verification/reader/README.md) · [later decoder experiment](../verification/reader/PAIRWISE.md) | **Open.** The original SQL control, `shared`, `text`, `adaptive` and `external` hit `elf-inline-data` at byte 976 with ZeroLang 0.17.0. Reproducing that diagnostic passes a regression check. It proves no end-to-end SQL claim. |
| Storage protocol | [Invariants](../INDEX-PROTOCOL.md) · [TLA+ retirement pilot](../verification/retirement/README.md) · [system validation plan](../INDEX-VALIDATION.md) | Nine finite TLC configurations and 16 replay cases. Two real design hazards involve reuse after confirmation and a delayed delete retry. Remote cleanup stays disabled. Models do not establish implementation correctness. |
| Query answers and failures | `guest` runs DuckDB differential tests, explicit refusals, spill and protocol checks against local Parquet, index tests and cleanup replays. | Remote protocol tests use local storage. [Archived live R2 trials](../benchmarks/results/remote_stream/measurements.json) are checked separately. |
| Performance | [SQL results](../benchmarks/results/sql-compact/README.md) · [Indexed R2 results](../benchmarks/results/elastic/README.md) · [spill results](../benchmarks/results/stream/README.md) | Compare both engines with the same index. For routine R2 tests, reuse the archived scan or estimate Parquet requests and bytes with `--plan-only --scan`. Reserve a real scan for a specific anomaly. Record the dataset, engine version, cache, threads, run count, reference answer, latency, traffic, peak memory and index lag. |

## Reproduce a run

```sh
python3 workspace/check.py tools
python3 workspace/check.py build
python3 workspace/check.py proofs
python3 workspace/check.py guest
python3 workspace/check.py full --record
```

The individual groups are useful for diagnosis. `full` runs their union once in order. It covers the named workspace checks. Larger campaigns, the [original kernel suite](../verification/README.md#run-from-the-project-root), production recovery tests and live network benchmarks have separate instructions.

- **Host.** [Setup](../examples/setup.sh) pins the packer at `.tools/zero` 0.14.1. The [proof toolchain](../verification/toolchain.py) uses a separate ZeroLang 0.17.0 and a Bitwuzla 0.11.1 launcher with a scoped MPFR path. Use Z3 5.1.0 and Unicorn 2.1.4. [TLC reproduction](../verification/retirement/README.md#reproduce-the-pilot) pins the 1.8.0 JAR. The runner uses Homebrew JDK 21 on this Mac when available.
- **Python.** The recorded comparison uses `.venv/bin/python` 3.12, DuckDB 2.0.1 and PyArrow 26.0.1. The [tool check](environment.py) reports actual versions and checks the packer digest. A package import alone cannot establish that the CPU emulator will execute.
- **Guest.** The local [Apple VM](../benchmarks/remote_stream/README.md#prepare-a-research-node) is `zerolang-parquet`, Linux ARM64. The guest uses `/store/parquet/duckdb`, `/tmp/zd-remote-meter` and read-only inputs at `/inputs`. The [index tests](../benchmarks/census/STUDY.md#guest-and-independent-checks) need the existing study inputs, Iceberg packages and a local Wrangler binding. The file-list CLI starts a separate network-isolated Apple container from the cached `rust:1.90-slim-bookworm` image. These checks never provision a VM or run a live R2 campaign.
- **Private data.** Keep receipts with object names, temporary files, credentials and raw output out of the portable record. The CLI uses `ZERODUCK_R2_BUCKET` only for explicit private R2 work. The runner unsets it.

**Mac resource use.** The [offline test transport](../benchmarks/census/guest_channels.py)
reuses an interactive connection to the existing Apple guest. On this
Mac with Apple container CLI 1.0.0, a single interactive `cat` command
left one pipe descriptor in the VM helper after the command finished.
A non-interactive command left the count unchanged. This is a local
observation. In a 25-command check with binary data, nonzero exits and
fresh process IDs, the adapter started one interactive session and the
helper held one additional pipe after exit. Reuse reduces this growth.
It cannot reclaim descriptors the Apple runtime has already retained.

On 31 December the five groups below ran 601 guest commands over 25
sessions, saving 576 interactive starts compared with one per command.
An idle-to-idle `lsof` count on the same `container-runtime-linux` process
rose from 13 to 38 pipe descriptors. A new nonblocking Mac pipe still
accepted 65,536 bytes. The final test setup also runs five nested CLI
commands using the original transport. The dashboard counts just the
commands handled through the shared sessions. Rerun the five groups together with
`python3 workspace/check.py ice-publication remote-protocol remote-physical replay index-tests`.
Count open pipes only after the last guest has closed. Commands in flight
also hold temporary descriptors. The observed counts can vary with test
concurrency and the Apple runtime version.

The five index and remote test groups launched through `workspace/check.py`
start a fresh Linux child for every command, with one connection per
concurrent command and a ceiling of 16 starts per host test process.
The adapter uses framed stdio and validates completion before reuse.
No new guest network, persistent server or on-disk message queue is
required. The session counters appear in the Checks tab and in the
portable record. Direct scripts and the timed worker pool keep their
usual transport. For the [isolated Docker comparison](../benchmarks/platforms/README.md#lightweight-local-comparisons-on-a-mac),
use the internal mirror when the broader emulator is unnecessary.
One private Linux volume serves the lab. Only the temporary offline
loader may write dataset bytes. Only the HTTPS mirror mounts the volume
during measurements, read-only. Repeated tests share verified files
until `lab_python laboratory stop`. See the [storage checks](../benchmarks/results/platforms/mirror.md)
for local disk costs and the separate Mac bind control.
The [Apple guest recipe](../benchmarks/vm/guests.sh) gives one offline VM
8 virtual CPUs and 5 GiB of memory. These are ceilings. Avoid running
both test environments during a simulator build. Use dedicated ARM64
Linux for long comparisons under pressure so a busy Mac cannot affect
a timing run. Closing the test lab leaves unrelated workloads alone.

The [local pool setup](../benchmarks/scatter/README.md#try-the-small-example)
also needs guest CPython 3.13.16 on this VM and two small schema witnesses.
Run `python3 workspace/check.py scatter-guest` for just the fixture suite
and its prerequisites. `scatter-report` reads the local trial archive.
`scatter` and `scatter-model` rerun the solver and TLC checks respectively.
`elastic-report` and `elastic-controls` audit the saved R2 measurements
and mobile charts. `elastic-binding` checks the GET-only adapter with Node
(tested on 22). `elastic-protocol` runs offline handover and transport
tests. `recovery-model` checks the four-task TLC model. None of these
commands starts the [live R2 campaign](../benchmarks/elastic/README.md#reproduce-the-evidence).

`pool-report` regenerates the [direct worker report](../benchmarks/results/platforms/README.md)
from its archived receipts. `pool-protocol` checks message and scheduling
limits, `pool-sharing` checks contention and ambiguous loss, and
`pool-controls` rejects altered evidence, unequal resource limits and
unpaired [S19 replays](../benchmarks/platforms/README.md#replay-the-million-group-comparison).
`sharing-model` reruns both
[shared capacity models](../verification/scatter/README.md#shared-capacity).
`pool-budget` checks the optional [retained pool](../benchmarks/platforms/README.md#keep-a-read-budget-across-process-restarts),
including file corruption, single ownership and process death. It caps
the ledger at 1 MiB and reserves 1 GiB free on the disk. `ledger-model`
checks the [replacement protocol](../verification/scatter/README.md#retained-read-budgets).
`pool-budget-report` checks 896 additional trial responses and the dashboard.
`confirmation-model` tests an exact completion ticket, two restarts and
six unsafe alternatives. [The retained budget checks](../benchmarks/platforms/test_budget.py)
include concurrent index reservations, a missing counter, stale worker
status, disk failures and exclusive ownership. `pool-controls` also
replays the [direct worker results](../benchmarks/platforms/compute_results.py)
from their receipts. Use [the lab recipe](../benchmarks/platforms/README.md#reproduce-the-direct-worker-tests)
for new timing runs. A live R2 calibration is always separate.
The [local AWS lab](../benchmarks/platforms/README.md#start-a-local-lab)
is optional. These checks use no cloud account, emulator or active pod.

## When something fails

Open `.build/workspace/<run>/run.json`, then the named check's `.log` and fresh JSON if present. `.build/workspace/latest.json` points to the latest completed attempt by content. `pass` means the stated expectation held, `blocked` means a prerequisite or runtime was unavailable, and `failed` means the check did not complete as expected. Inspect signals, comparison differences and missing receipts. Preserve the first failure when retrying. The runner serializes its own checks to avoid competing builds.

| Symptom seen during setup | Interpretation and next check |
|---|---|
| Many nonempty `.err` files | The 30 December review found 27 [MovieLens logs](../benchmarks/movielens/stream_check.py) and 83 archived goal logs containing only digest lines. Stderr alone cannot establish success or failure. Check the command exit, expected row count and digest. Without evidence, the outcome is unknown. |
| Emulator exited on signal 4 | Two checks stopped in the restricted environment. The same recipes completed with the installed host emulator. Record the environment as part of the result. |
| The solver reaches its deadline but uses almost no CPU | [macOS process diagnostics](#a-solver-timeout-on-macos) explain two observed delays on 31 December. `history` associates the exception excerpt with a unique complete receipt in the same log for temporary proof directories. Missing or ambiguous evidence leaves the cause unresolved. |
| Solver returned `UNKNOWN` | A 60 s Bitwuzla timeout on the join `endpoints` contract and a Z3 timeout on the historical `count_4568` diagnostic both failed the run. The join inputs matched prior receipts byte for byte. Six isolated ZeroLang replays passed. The cause of that delay remains unknown. Keep the failed receipt and rerun the same check with both solvers. |
| Bitwuzla timed out on `default_2963` | On 31 December Z3 finished in 2 ms and the second solver timed out after 60 s. Six isolated runs with the same code, spec, hints, solver versions and query bytes all passed. Bitwuzla took 10–13 ms on the affected condition in those runs. The cause remains unknown. Keep both solvers enabled. |
| `capture-size` returned `UNKNOWN` | The 31 December run at `7c42a37` failed `wide` after 60.85 s. The log had only the first 400 bytes of the receipt, so it could not identify which solver or condition stalled. Six isolated replays matched the reviewed code, specs, hints and query digests. Both solvers agreed on both conditions each time. The [fragment runner](../verification/index_creation.py) now copies an inconclusive receipt to the private check log before deleting its temporary directory. Keep the timeout and both solvers unchanged. |
| Reader proof inventory refused the logging change | The run at `7dbcb3a` passed the wide-index proof but changed a helper pinned by four historical proof archives. Restored the exact `verification/images.py` bytes and moved the diagnostic to the index fragment runner. Check `reader-archive` and `python3 -B -S publication/evidence.py` before a full run after proof harness changes. |
| S13 package hash changed | An early attempt to share Apple sessions modified `remote_stream/runtime.py`, which ships in the worker ZIP. The test modules now install the launcher just for the duration of their own tests. The original package matches the unchanged [isolation receipt](../benchmarks/results/scatter/isolation.json). Run `scatter-report scatter-controls` after changing any [packaged source](../benchmarks/scatter/package.py). |
| Apple runtime reported a stopped container | One CLI test lost its exit status. The same `stream-cli` test passed on rerun. A runtime failure cannot stand in for an expected SQL rejection. |
| Worker metrics appeared mid-line in a test log | The Apple guest forwarded a JSON receipt between two pieces of unittest progress. The [fixture runner](../benchmarks/scatter/qualify.sh) now captures that receipt separately and emits it after the guest exits. The workspace still checks the complete JSON and both test counts against the same reference. |
| A 128 MiB loader died while staging 409,700 tiny files | The [local importer](../benchmarks/results/platforms/mirror.md#why-setup-needs-a-separate-limit) now limits each process to 16,384 references. Failure leaves the dataset unavailable for the trial. A retry discards the partial file and verifies completed objects. Cold and recovered runs matched in 26 sessions each. |
| SQL capability page drift | The generator had lost the streaming and R2 notes. `audit` now checks [its output](../benchmarks/sql/capabilities.py) against the [published table](../engine/sql/CAPABILITIES.md). |
| Result mismatch | Stop the claim, save the fixture and exact reproduction in [open issues](../BUGS.md) or [fixed cases](../FIXED.md), and keep the previous reference until the change is understood. |

### A solver timeout on macOS

On 31 December 2026 the analytical check and two full attempts at
`fb17a90` and `834b508` reported Bitwuzla timeouts on different
fragments. Both full attempts failed. The same formulas passed in
isolation. Keep the failed receipts and the 60-second deadlines.

| Fragment | Timed condition | Query SHA-256 prefix | Bitwuzla ms on six isolated replays |
|---|---|---|---|
| `product-scale` | Return value | `2950d8af5428` | 17, 14, 13, 43, 17, 18 |
| `measure_ref` | Satisfiable preconditions | `ed7b87682b9c` | 12, 10, 12, 10, 11, 15 |
| `left-child` | Return value | `a1c6ebd70ad3` | 11, 10, 12, 12, 12, 12 |
| `extrema` | Memory access | `02c2f468ae8d` | 25, 22, 22, 23, 20, 20 |
| `split-pair` | Satisfiable preconditions | `95f5df0dd30b` | 14, 17, 11, 11, 12, 32 |

For the last two stalls the Mac showed one idle Z3 child and one
exited child waiting for its parent to collect its status. All 49
samples taken over one second during `extrema` showed the parent in
`scr_children_wait` inside `kevent`. This fits a
[reported macOS event race](https://github.com/vercel-labs/scriptc/issues/5788)
in [scriptc 0.6.0](https://github.com/vercel-labs/zerolang/blob/v0.17.0/package.json).
The runtime can consume its [one-shot notification](https://github.com/vercel-labs/scriptc/blob/v0.6.0/packages/runtime/src/scr_child.c#L5922-L5935)
before macOS makes the exit status available. The next timer may be
the solver deadline. The earlier three cases lack live process samples.

Run `.venv/bin/python -B workspace/check.py analytics joins disk-merge scatter`
for a focused repeat. Compare code, specification, hints and query digests
on each replay. As an independent diagnostic, we also ran the same
`prove` arguments through Node 26.14.0 and the
[ZeroLang 0.17.0 source](https://github.com/vercel-labs/zerolang/tree/835078a1acce3345f7a3c68610b216d37d1b4c71)
with the same solvers. All 14 emitted formulas matched byte for byte.
The successful receipts differed only in timing. The release check
continues to require the pinned binary. No automatic retries.

On 2 January a fresh run timed out in Bitwuzla on the non-vacuity
checks for `product-scale` (`26b275fd5c3d`) and `to_build`
(`ecfee04ad690`). Z3 returned SAT for both. For `to_build` the Mac
showed an idle Z3 child, an exited child and all 88 samples in
`scr_children_wait` inside `kevent`. Six isolated replays of each
fragment produced matching code, spec, hints and condition-set digests.
Both solvers agreed on every condition. The first condition took
11–30 ms and 12–15 ms respectively. The failed run remains in local
history. A full clean pass is still required to replace the record.

The 2 January direct spill check also hit this symptom on `projection`.
The non-vacuity query (`4c714fc50232`) had Z3 SAT and Bitwuzla timeout.
Of seven isolated replays, six matched the reviewed receipt, including
all code, spec, hints and SMT query hashes. They took 10–37 ms for that
condition. The fifth replay timed out instead on the memory condition
(`0b6fd2aacefa`, Z3 UNSAT). That replay showed an idle Z3 child and
an exited child. All 48 samples showed `scr_children_wait` in `kevent`.
No repetitions were substituted into the suite and neither solver nor
deadline changed. An earlier partial run caught a separate cached-plan
setup error in the join range emulator, fixed for both current overlays.

A later run passed the spill proof and stopped in the historical
`reader-boundary` overflow control. Both solvers agreed on all three
conditions and correctly refuted the claim that a 32-bit counter can
return 4,294,967,296. ZeroLang returned a null counterexample after
5.37 seconds, so the check failed. Six isolated runs with identical
inputs each produced the complete unweakened counterexample in 63–98 ms.
All other receipt fields matched after dropping timings. The missing
model remains unexplained. Keep requiring the model and a complete run.

## Where to update things

- **Priorities and decisions** live in [ROADMAP.json](../ROADMAP.json). Keep stable IDs and acceptance checks. The [long plan](../PLAN.md) records history. The [scale plan](../TPCH-PB-PLAN.md) gives the individual experiments.
- **Code, contracts and tests** live in [engine](../engine), [verification](../verification), [tests](../tests) and [benchmarks](../benchmarks). Register repeatable checks in [suites.py](suites.py). [facts.py](facts.py) binds saved evidence to source and reader defaults. Keep the public capability table and the generator together.
- **Artifacts** go under `.build/` for machine-local work or `output/` for exports. The [result archive](../benchmarks/results) holds reviewed references. The source checkout is `master`. Hosted CI and `gh-pages` have separate worktrees. No publication follows from running these checks.
