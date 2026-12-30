# Query a pinned local snapshot with several workers

[Results](../results/scatter/README.md) · [Checks](../../verification/scatter/README.md) · [Memory](../../engine/MEMORY.md#local-scatter-and-gather) · [Next steps](../../TPCH-PB-PLAN.md#s12-scattergather-queries-across-readers)

Use this experimental reader to split **one** selective aggregate over a
prepared local ZDR1 directory. It accepts the three-column CELLxGENE study
schema with a single signed INT32 equality on `feature_id`. Choose `COUNT(*)`,
`SUM(value_count)`, both in that order or one integer key with `COUNT(*)`
and `GROUP BY`. Use `ORDER BY 2 DESC,1` for deterministic ranking.
Try ordinary SQL or the serial [file-list reader](../../engine/sql/stream/README.md)
for other queries. The direct `--r2-pin` path uses a single SQL reader.
The [isolated R2 mode](../elastic/README.md) adds remote tasks, conditional
checkpoints and explicit resume to the same worker contract.

## Try the small example

From the repository root, use the [workspace tools](../../workspace/README.md)
and a Linux ARM64 target. The host generates test files with PyArrow 26.0.1
and calculates separate answers using DuckDB 2.0.1. The CLI itself needs
Python 3.11+ with assertions enabled and the packed executables. On a Mac
use the [prepared Apple VM](../remote_stream/README.md#prepare-a-research-node).
The guest runtime below is needed only when using that VM. The launcher
expects this exact runtime directory.

```sh
# Once on a Mac, install into the read-only guest input mount from the host.
uv python install cpython-3.13.16-linux-aarch64-gnu \
  --install-dir .build/vm-input/scatter-runtime --no-bin --no-cache
```

```sh
bash engine/sql/remote/build.sh --check
bash engine/sql/scatter/build.sh --check
.venv/bin/python -B benchmarks/remote_stream/witness.py
source benchmarks/remote_stream/env.sh
# Use an unused directory for each generation. No R2 or Iceberg required.
sample=$(mktemp -d .build/vm-input/scatter-example.XXXXXXXX)
.venv/bin/python -B benchmarks/scatter/fixtures.py "$sample"
sql='SELECT cell_id,COUNT(*) n FROM t WHERE feature_id=7 GROUP BY 1 ORDER BY 2 DESC,1 LIMIT 1'
./zeroduck --local-pin "$sample/first/pin" --readers 4 --batch-files 1 -q "$sql"
# 42,48
./zeroduck --local-pin "$sample/second/pin" --readers 2 --scan -q "$sql"
# 11,200
```

The two pins are different snapshots of the same test table. In the first,
key 42 loses in every file and wins across files. Local top-one pruning would
give the wrong answer. The test also includes one repeated file and mandatory
groups without complete index coverage.

Keep the receipt beside `objects/` and optionally `data/`. With no separate
data directory the data objects also live in `objects/`. Mac guest inputs
must be under `.build/vm-input/`. The receipt and all objects must come from
a trusted, verified publisher. `--scan` uses the same inventory and stages
all row groups. It is a matched control. An independent full-file scan in
DuckDB checks for omissions from that inventory.

## How one query works

1. **Pin and plan.** [The coordinator](coordinator.py) reads one receipt
   and starts a ZeroLang [planner](../../engine/sql/remote/README.md).
   The planner binds the original SQL against a pinned schema, selects
   index intervals and groups, and plans byte ranges. The host walks the
   immutable directory and carries mandatory groups along with hits. File
   ordinals must increase. Two occurrences with the same content digest
   remain two contributions.
2. **Assign a batch.** Each `ZDS1` descriptor contains the snapshot digest,
   a fresh query ID, original SQL, worker binary digest, sequence number,
   budgets and the ordered projected files. Each file carries its object
   identity, footer, group spans and checksums, selected slots and ranges.
   A SHA-256 digest covers the canonical JSON. The delivery message is only
   `{"version":"ZDS1","key":"<task digest>","attempt":1}`. A retry changes
   the attempt number and reuses exactly the same descriptor. Local paths
   and credentials stay outside the message. Hashes detect accidental
   mismatches. Authorization and a trustworthy worker are assumptions.
3. **Read and reduce.** [The worker](worker.py) decodes the descriptor,
   validates the selected spans, checks each group digest and stages a
   sparse projection. [The partial executable](../../engine/sql/scatter/partial.hex)
   binds and runs the SQL, rechecks the filter and writes complete state.
   It can spill. Even with `LIMIT 1` every group reaches the final merge.
4. **Commit once.** A worker must close its result and exit successfully.
   The receipt binds the task key, number, attempt, result length, digest
   and counters. The coordinator holds early results on disk until all prior
   tasks arrive. A missing process or delivery may be retried. It reserves
   the whole task's reads again. A late obsolete reply contributes nothing.
   Conflicting live results, corrupted objects and exhausted limits abort.
   The worker may run several times. Its successful contribution is used once.
5. **Gather and release.** The host forwards opaque bytes in task order.
   [The gatherer](../../engine/sql/scatter/gather.hex) consumes them
   speculatively. The coordinator checks every digest and compares completed
   batches, selected file counts and transfer totals with the sealed plan.
   Only then does it send the closing frame and EOF. The gatherer combines
   counts, sums, NULLs and spilled groups, ranks globally and renders CSV.
   The CLI checks the final exit, counts, spool size and hash before writing
   to stdout. A downstream I/O failure during that final copy can still
   interrupt delivery. Check the exit status.

The planning, partial and final query programs are hand-authored ZeroLang.
Python is the transport and scheduler. It handles task metadata, verification,
file projections, process I/O and retries. It never combines SQL partials,
picks a winning key or computes an aggregate for ZeroDuck. [The DuckDB adapter](duck_control.py)
is used only by the comparison harness.

## Bounded execution

| Setting | Default | Scope |
|---|---:|---|
| `--readers` | 2 | 1–16 concurrent native readers. Queued, running and completed but unmerged tasks share a window of twice this number. |
| `--batch-files` | 4 | 1–8 occurrences. At most 1,000,000 serialized bytes per task. |
| `--attempts` | 2 | 1–4 total per task, including the original attempt. |
| `--groups-in-memory` | 8,192 | 1–131,072 non-NULL keys per reader and again at the gatherer. |
| `--scratch-mib` | 256 | Spill allowance per reader and per gatherer. Zero disables spill. |
| `--stage-mib` | 8,192 | Divide across readers. Charge logical object length, even for a sparse file. |
| `--partial-mib` / `--exchange-mib` | 32 / 512 | Maximum one partial and cumulative accepted result bodies. Pending attempts also need disk. |
| `--data-mib` / `--reads` | 8,192 / 65,536 | Attempt reservations, including retries. |
| `--index-mib` / `--index-gets` | 256 / 16,384 | Directory traffic per query. |
| `--result-mib` | 256 | Final CSV including the optional private spool. |

Use `--stats` for counts, timings, spills, high-water marks and byte totals
on stderr. The single-machine mode owns no durable query state. A lost
coordinator means restarting from the pinned snapshot. Temporary directories
normally disappear on exit. Abrupt termination can leave debris. Admission
limits are separate from OS or container memory and disk enforcement.
Each worker and the final merge still reserve 660 MiB of virtual address
space for their fixed plan and scratch regions. File mappings, the stack
and runtime are extra. The [memory notes](../../engine/MEMORY.md#local-scatter-and-gather)
explain the separate address-space tests. Use a larger allowance for the
coordinator and its concurrent workers than for one small isolated task.

## Worker package and cloud boundary

```sh
dest=$(mktemp -d .build/scatter-package.XXXXXXXX)
python3 -B -S benchmarks/scatter/package.py "$dest/app" --zip "$dest/worker-arm64.zip"
(cd "$dest/app" && shasum -a 256 -c SHA256SUMS)
```

[The package](package.py) contains the 60,352-byte Linux ARM64 worker,
the standard-library transport sources and checksums. It omits the planner,
gatherer, index, manifest, credentials and Python runtime. In the test,
the mounted adapter resolves `ZD_TASKS/<task digest>`, `ZD_DATA/<content digest>`
and `ZD_RESULTS/<result digest>`. It links a complete body into the
result directory before returning a receipt. Supply a private writable
temporary directory and a result filesystem with hard links. Bind the
three directories outside the task. Delivery and object lifecycles remain
the operator's responsibility.

- **Command.** Run `python3 -B -S entry.py` inside the package with one
  small JSON event on stdin. The receipt goes to stdout. This is the
  proposed container entry point for a bounded job or queue consumer.
- **Handler.** The same [entry module](entry.py) exports
  `entry.lambda_handler(event, context)`. It checks for at least a second
  of remaining execution time around the task fetch, between range reads
  and before publication. It polls every 50 ms while waiting for native
  output. Cancellation terminates the native reader and discards the
  attempt. A blocking filesystem call can still exceed the deadline.
  Losing the reply after a successful link can leave an unreferenced body.
- **What ran.** The [local suite](test_scatter.py) extracts the ZIP into an
  isolated directory and runs both entry points as independent processes.
  It compares the entire partial, kills a worker in a separate test and
  forces a result to be stored before its reply is lost. Three complete
  queries switch from command to handler on retry.
- **R2 prototype.** S14 uses [a separate relay](../elastic/fleet.py) and
  read-only guests on one Mac. The [R2 measurements](../results/elastic/README.md)
  include upload and download bytes for partials. S12 tests ownership and
  replay on R2. A guest crash can leave an unreferenced upload.
- **What remains.** S14 must verify real delivery, cleanup and cancellation
  in the target environments. One possible first integration uses an
  [ARM64 Lambda function](https://docs.aws.amazon.com/lambda/latest/dg/foundation-arch.html)
  with a [Python handler](https://docs.aws.amazon.com/lambda/latest/dg/python-handler.html)
  and an ARM64 EKS pod sharing a test filesystem via
  [Lambda file-system access](https://docs.aws.amazon.com/lambda/latest/dg/configuration-filesystem.html)
  and the [EKS EFS driver](https://docs.aws.amazon.com/eks/latest/userguide/efs-csi.html).
  The mounted adapter assumes local filesystem semantics. The R2 relay
  relies on the Mac. The example makes no AWS calls. Independent host
  recovery, automatic takeover and cost-based scaling
  are separate [roadmap items](../../TPCH-PB-PLAN.md#s12-scattergather-queries-across-readers).

### Replay the package without the checkout

With the Mac research VM, guest Python and a cached Debian ARM64 image
already available, run this from the repository root. `ZD_TEST_IMAGE`
is the local base image. It supplies the Linux environment and glibc.
The test mounts its own Python interpreter. The example uses the existing
research image, with no Rust toolchain involved in the query.

```sh
ZD_TEST_IMAGE=rust:1.90-slim-bookworm bash benchmarks/scatter/isolate.sh
```

The [test](isolation.py) first runs five synthetic queries through the
coordinator and checks each final answer against its original DuckDB
reference. It captures 13 tasks and their expected partial digests,
lengths and counters. A fresh network-disabled Linux guest runs both
entry points on every task under a non-root account. Its only host mounts
are the extracted package, runtime, synthetic Parquet files and replay
inputs. The test checks every result object and temporary directory.
The output folder contains a ZIP and a report. A repeated capture uses a
new query ID, so compare the result bytes and counts across captures.
The small guest is a portability check. Measure real memory, scratch and
request budgets with each production workload before sizing a pod.

## Disk space

In an Apple VM, check `df -h /inputs /tmp /store`. The read-only `/inputs`
mount reflects available Mac storage. The guest root can report hundreds
of GiB available even when macOS has almost none. Repeated temporary
projections can grow the sparse VM image long after Linux unlinks them.

Before copying data and between timings, [both benchmark drivers](space.py)
check host free space and the guest filesystem independently. The host
reserve defaults to 24 GiB plus estimated writes. The guest needs 1 GiB
beyond those writes. `ZD_SCATTER_RESERVE_GIB` sets the host margin in
whole GiB. In the Apple VM pass it to `container exec` via `env`.
A refusal stops the campaign. Keep the completed rows and mark the missing
trial. This guard is specific to the timing drivers. It cannot bound
other applications or prevent a disk filling during a trial. The query
CLI still has its own staging, spill, partial and output budgets.

## Check and reproduce

```sh
# With the guest and tools prepared
bash benchmarks/scatter/qualify.sh
# With only archived evidence and Python
python3 -B -S benchmarks/scatter/report.py --check-dashboard
python3 -B -S benchmarks/scatter/test_report.py -v
```

To repeat the larger trials use fresh names. The first command needs the
existing [private study material](../remote_stream/README.md), a verified
local pin and the original files on the same volume. It hard-links those
files. The other two fixtures are generated independently. No upload is
needed. The full staging control causes substantial temporary disk writes.

```bash
source benchmarks/remote_stream/env.sh
py=.venv/bin/python
"$py" -B benchmarks/scatter/prepare_real.py
"$py" -B benchmarks/remote_stream/capacity.py --out .build/vm-input/sg-pb
"$py" -B benchmarks/remote_stream/distinct.py --out .build/vm-input/sg-distinct
vm=(container exec zerolang-parquet env PYTHONPATH=/scripts/movielens:/scripts/remote_stream:/scripts/scatter /inputs/scatter-runtime/cpython-3.13.16-linux-aarch64-gnu/bin/python3.13 -B -S)
out=$(mktemp -d .build/scatter-run.XXXXXXXX)
"${vm[@]}" /scripts/scatter/bench.py /inputs/sg-real --cases selective --runs 3 > "$out/cell.jsonl"
"${vm[@]}" /scripts/scatter/stress.py capacity /inputs/sg-pb > "$out/capacity.jsonl"
"${vm[@]}" /scripts/scatter/stress.py distinct /inputs/sg-distinct > "$out/distinct.jsonl"
python3 -B -S benchmarks/scatter/report.py --collect "$out/cell.jsonl" "$out/capacity.jsonl" \
  "$out/distinct.jsonl" --output "$out/checked.json"
```

Keep newly collected reports separate from the reviewed archive until the
results and setup have been checked. The [evidence page](../results/scatter/README.md)
states what each measurement includes.
