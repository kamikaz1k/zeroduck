# ZeroDuck working area

[Current tasks](../ROADMAP.json) · [Open the dashboard](../benchmarks/movielens/README.md#review-gaps-and-next-steps) · [Last recorded run](record.json) · [Test recipes](suites.py) · [Proof evidence](../verification/README.md)

**Current goal.** S14 needs direct reads from R2 on independent machines.
The [local runtime tests](../benchmarks/results/platforms/README.md)
cover direct signed reads from an emulated store, two logical worker nodes,
S12 disk recovery, S15 bursts, S16 node loss and S17 shared scheduling.
The separate [real R2 tests](../benchmarks/results/elastic/README.md)
used a Mac relay. [Physical host failure and managed AWS](../TPCH-PB-PLAN.md#s12-scattergather-queries-across-readers)
remain open. S01 tracks the separate Iceberg publishing limit.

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

## Which program ran?

| Path | Implementation | Scope |
|---|---|---|
| `--worker-pool CONFIG --pin FILE` | [Guide](../benchmarks/platforms/README.md) · [Handler](../benchmarks/platforms/remote_worker.py) · [Scheduler](../benchmarks/platforms/sizing.py) · [Shared capacity](../benchmarks/platforms/shared.py) | Direct signed Parquet GETs with a compressed reply. The coordinator reads the index. Python manages transport and scheduling. Linux ARM64 ZeroLang executes SQL. Up to four slots by default, auto by request. Optional local disk uses fixed readers. |
| `--local-pin` | [Local planner, 60,352-byte worker and 60,736-byte gatherer](../engine/sql/scatter) | One prepared local ZDR1 directory. Feature equality, scalar count and sum or grouped count. [Python scheduler](../benchmarks/scatter/coordinator.py) dispatches opaque tasks. The coordinator must survive the query. |
| `--r2-pin --readers N` | [Isolated workers](../benchmarks/elastic/README.md) · [Coordinator](../benchmarks/elastic/query_job.py) · [GET-only binding](../benchmarks/elastic/read.mjs) | Same aggregate subset. Local pipes carry assignments and counts. Workers can retry. Rerun after coordinator loss. |
| `--checkpoint-dir NEW_DIR` or `--resume-job DIR` | [Local storage](../benchmarks/elastic/attached.py) · [Checkpoint protocol](../benchmarks/elastic/journal.py) | Same read-only requests, optional process restart using one trusted disk. The separate legacy `--r2-checkpoints` experiment persists jobs and replies in R2. Both require retained inputs and explicit cleanup. |
| `./zeroduck` and `-q` | [Launcher](../zeroduck) → [reader selection](../table) → [SQL](../engine/sql/README.md) | Default `shared` reader, 74,204 bytes. Filtered aggregates, exact distinct, ranking and restricted integer inner joins. See [28 capability rows](../engine/sql/CAPABILITIES.md). |
| `--files-from` | [Counted list and spill](../engine/sql/stream/README.md), 60,208 bytes | One file at a time. Scalar integer aggregates or one signed key and grouped `COUNT(*)`. Merge counts before ranking. |
| `--r2-pin` | [Range planner and reader](../engine/sql/remote/README.md), 62,192 and 60,288 bytes | One immutable prepared snapshot. ZeroLang binds SQL, selects ranges, decodes, aggregates and spills. [Python transport](../benchmarks/remote_stream/query.py) walks the trees, downloads, checks integrity and hands off files. One reader owns the aggregate. |
| Index creation | [Packed code](../engine/index/README.md) · [Iceberg adapter](../benchmarks/census/STUDY.md) · [Page publication](../benchmarks/remote_stream/README.md#what-a-reader-receives) | Build key → candidate row-group mappings. Publish immutable coverage for a pinned version. Unknown coverage requires a scan or a refusal. Recheck the SQL predicate. |
| Historical controls | [Sizes](../benchmarks/results/sizes/README.md) · [joins](../benchmarks/results/sql-compact/README.md) | The 57,008-byte single-table image is a separate control. `ZERODUCK_SQL_READER` also selects `buffered`, `decoder` or `baseline`. The default is `shared`. Compare hashes even when lengths agree. |

The [memory map](../engine/MEMORY.md) and [layout checks](../tests/layout.sh) cover static regions and selected branches. Use trusted Parquet inputs. An assertion about a particular layout, query or benchmark applies only to that build and workload.

## Budgets and scale

| Stage | Default or format limit | Authority |
|---|---|---|
| Direct workers | Up to 16 slots per pool. 3,000,000 bytes per request, 5,900,000 per reply, 320 MiB local reservation per worker. Default 256 MiB of assigned ranges in flight per query. | [CLI](../benchmarks/platforms/pool_cli.py) · [budgets](../benchmarks/platforms/README.md#how-the-scheduler-works) |
| Local workers | Two readers, four occurrences per task and two attempts. At most twice the reader count in flight. Each process gets its own 8,192-key and 256 MiB spill allowance. | [Limits](../benchmarks/scatter/scatter_limits.py) · [admission](../benchmarks/scatter/README.md#bounded-execution) |
| Local result transfer | 32 MiB per attempt and 512 MiB cumulative accepted state. Logical staging defaults to 8,192 MiB divided by the reader count. | [Worker](../benchmarks/scatter/worker.py) · [memory map](../engine/MEMORY.md#local-scatter-and-gather) |
| Isolated R2 workers | Default 2 of at most 4 VMs, 2 files per task, 3 attempts. Default 4,096 MiB of data, 48 MiB scratch per process, 8 MiB per partial, 512 MiB accepted, 32 MiB checkpoint log and 64 MiB of CSV. | [CLI](../benchmarks/elastic/command.py) · [request budgets](../benchmarks/elastic/objects.py) · [guest admission](../benchmarks/elastic/fleet.py) |
| Iceberg inventory | 4,096 files per compatibility capture. The smaller of the 65,536-file directory budget and 4,096-file fetch budget wins. | [Budget](../benchmarks/census/ice_limits.py) · [inventory](../benchmarks/census/ice_parts.py) |
| Remote physical layout | At most 64 row groups per file, 65,535 footer bytes, 8 MiB per group range and 98,000,000 bytes per projected file. | [Page format](../benchmarks/remote_stream/r2_pages.py) |
| Reader working set | 8 files per frame by default, up to 64. Two projected file slots, six download workers and eight cached pages of up to 256 KiB. | [Options and queue](../benchmarks/remote_stream/query.py) · [wire protocol](../benchmarks/remote_stream/runtime.py) |
| Grouping | `--groups-in-memory` defaults to 131,072 local or 8,192 remote non-NULL keys. `--scratch-mib` defaults to 256. Zero forbids spill. | [Spill contract](../engine/sql/stream/README.md#limits-and-reporting) |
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

**Keep three trials separate.** The [R2 results](../benchmarks/results/remote_stream/README.md) cover a real 3,603,055,378-byte CELLxGENE snapshot of 45 files, an independent 4,097-object fixture that bypassed Iceberg capture, and a 1,953,125-file model using 39 small source files. The last models a petabyte's file count. It never read a physical petabyte. The [64-bit TPC-H study](../benchmarks/results/tpch/README.md) is a different experiment. No complete TPC-H query has been qualified through ZeroDuck against the [22 reference answers](../benchmarks/results/tpch/sf1-reference.json).

## What counts as evidence?

| Claim | How to verify it | Boundary |
|---|---|---|
| R2 delivery and replay | [Read-only and earlier checkpoint timings](../benchmarks/results/elastic/README.md) · [recovery model](../verification/scatter/README.md#recovery-model) · [negative controls](../benchmarks/elastic/test_audit.py) | One Mac. Direct replies, optional attached disk, manual restart and a retained pin. Local checkpoints cap payloads at 1 GiB per job and leave 1 GiB free on their volume. The 200-state model assumes atomic conditional writes. The relay and storage implementation have no whole-system proof. |
| Local delivery | [S13 protocol checks](../verification/scatter/README.md) · [86 completed trials](../benchmarks/results/scatter/README.md) · [26 isolated invocations](../benchmarks/results/scatter/isolation.json) | TLA+ explored 604 states at three tasks, two live slots and two attempts. Five retries in 185 generated comparisons at 1–16 readers. One direct control interrupted. No cloud, durable recovery or general distributed SQL claim. |
| Code layout and identity | `build` packs readers, checks [negative layouts](../tests/sql/layout.sh), verifies digests and matches instruction slices. | ELF describes the Linux executable. A valid memory map alone says nothing about SQL results. |
| Local instruction properties | `proofs` runs the [nine contract sets](suites.py) and six abstract index models. [Proof inventory](../verification/README.md) links to premises, concrete examples and saved receipts. | Z3 discharged 39 writer conditions. Bitwuzla checked the 37 eligible ones. `emit-posting-key` and `mark-membership` each have one Z3-only condition. A deliberately false contract must be refuted. |
| Whole-reader verification | [Reader investigation](../verification/reader/README.md) · [later decoder experiment](../verification/reader/PAIRWISE.md) | **Open.** Both the original SQL control and shared reader hit `elf-inline-data` at byte 976 with ZeroLang 0.17.0. Reproducing that diagnostic passes a regression check. It proves no end-to-end SQL claim. |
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
`pool-controls` rejects altered evidence. `sharing-model` reruns both
[shared capacity models](../verification/scatter/README.md#shared-capacity).
`pool-budget` checks the optional [retained pool](../benchmarks/platforms/README.md#keep-a-read-budget-across-process-restarts),
including file corruption, single ownership and process death. It caps
the ledger at 1 MiB and reserves 1 GiB free on the disk. `ledger-model`
checks the [replacement protocol](../verification/scatter/README.md#retained-read-budgets).
`pool-budget-report` checks 896 additional trial responses and the dashboard.
The [local AWS lab](../benchmarks/platforms/README.md#start-a-local-lab)
is optional. These checks use no cloud account, emulator or active pod.

## When something fails

Open `.build/workspace/<run>/run.json`, then the named check's `.log` and fresh JSON if present. `.build/workspace/latest.json` points to the latest completed attempt by content. `pass` means the stated expectation held, `blocked` means a prerequisite or runtime was unavailable, and `failed` means the check did not complete as expected. Inspect signals, comparison differences and missing receipts. Preserve the first failure when retrying. The runner serializes its own checks to avoid competing builds.

| Symptom seen during setup | Interpretation and next check |
|---|---|
| Many nonempty `.err` files | The 30 December review found 27 [MovieLens logs](../benchmarks/movielens/stream_check.py) and 83 archived goal logs containing only digest lines. Stderr alone cannot establish success or failure. Check the command exit, expected row count and digest. Without evidence, the outcome is unknown. |
| Emulator exited on signal 4 | Two checks stopped in the restricted environment. The same recipes completed with the installed host emulator. Record the environment as part of the result. |
| Solver returned `UNKNOWN` | A 60 s Bitwuzla timeout on the join `endpoints` contract and a Z3 timeout on the historical `count_4568` diagnostic both failed the run. The join inputs matched prior receipts byte for byte. Six isolated ZeroLang replays passed. The cause of that delay remains unknown. Keep the failed receipt and rerun the same check with both solvers. |
| Apple runtime reported a stopped container | One CLI test lost its exit status. The same `stream-cli` test passed on rerun. A runtime failure cannot stand in for an expected SQL rejection. |
| Worker metrics appeared mid-line in a test log | The Apple guest forwarded a JSON receipt between two pieces of unittest progress. The [fixture runner](../benchmarks/scatter/qualify.sh) now captures that receipt separately and emits it after the guest exits. The workspace still checks the complete JSON and both test counts against the same reference. |
| SQL capability page drift | The generator had lost the streaming and R2 notes. `audit` now checks [its output](../benchmarks/sql/capabilities.py) against the [published table](../engine/sql/CAPABILITIES.md). |
| Result mismatch | Stop the claim, save the fixture and exact reproduction in [open issues](../BUGS.md) or [fixed cases](../FIXED.md), and keep the previous reference until the change is understood. |

## Where to update things

- **Priorities and decisions** live in [ROADMAP.json](../ROADMAP.json). Keep stable IDs and acceptance checks. The [long plan](../PLAN.md) records history. The [scale plan](../TPCH-PB-PLAN.md) gives the individual experiments.
- **Code, contracts and tests** live in [engine](../engine), [verification](../verification), [tests](../tests) and [benchmarks](../benchmarks). Register repeatable checks in [suites.py](suites.py). [facts.py](facts.py) binds saved evidence to source and reader defaults. Keep the public capability table and the generator together.
- **Artifacts** go under `.build/` for machine-local work or `output/` for exports. The [result archive](../benchmarks/results) holds reviewed references. The source checkout is `master`. Hosted CI and `gh-pages` have separate worktrees. No publication follows from running these checks.
