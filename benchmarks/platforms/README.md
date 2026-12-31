# Indexed queries on a worker pool

[Controlled reads and recovery](../results/platforms/compute.md) · [Earlier comparisons](../results/platforms/README.md) · [Protocol checks](../../verification/scatter/README.md#shared-capacity) · [Research roadmap](../../ROADMAP.json)

The coordinator reads the index for an immutable snapshot. A task contains
a small set of projected row groups and short-lived permission to fetch
its exact byte ranges. The worker reads Parquet from the object store
and returns one compressed partial result directly. **Index and data
objects are read-only during queries.** Publishing fixtures is a separate
step. Neither the Lambda worker nor the pod needs a shared directory.

The [distributed SQL trials](../results/platforms/relations.md) and
[merger comparison](../results/platforms/reducers.md) use four isolated
Linux ARM64 workers and one coordinator on one Mac. The same workers
read and reduce. Only the emulated object store or local mirror can open
the Parquet files. Both engines share the same resource limits.
[S14, S12 and S17](#reproduce-the-direct-worker-tests) cover
reads, restart during table rewrites and contention for a fixed pool.

The same ARM64 program runs in the [AWS Lambda Runtime Interface Emulator](https://github.com/aws/aws-lambda-runtime-interface-emulator)
and in Kubernetes pods. The tests used the [Amazon EKS Distro](https://aws.amazon.com/eks/eks-distro/)
node image in the [EKS Anywhere release bundle](https://anywhere-assets.eks.amazonaws.com/releases/bundles/134/manifest.yaml)
with [kind](https://kind.sigs.k8s.io/). All ran on one Mac. The store was
the S3 API of [AWS Emulator](https://docs.aws.amazon.com/emulator/latest/userguide/what-is-service.html)
for small fixtures and a private HTTPS range server for CELLxGENE.
It is intended for development. These timings describe the local setup.
The earlier [private R2 measurements](../results/elastic/README.md) used
a Mac relay. Direct access to R2 from a hosted worker, managed Lambda,
managed EKS, IAM and provider billing still require separate tests.

## Try an indexed read

For large ordered group counts, see [the dedicated peer pool](../../engine/sql/exchange/README.md)
and [one, two and four reducer timings](../results/platforms/reducers.md).
The default remains one merger at the coordinator.

Use a [prepared lab](#start-a-local-lab) or configure [your own endpoints](#deployment-boundary).
Put `--worker-pool` first. One trusted ZDR1 pin selects one table version.
The SQL subset accepts a single integer equality on `feature_id` and
`COUNT(*)`, `SUM(value_count)`, both, or counts grouped by `cell_id`.
The full local SQL reader has broader coverage.

For the dedicated Linux pool, the [distributed SQL preview](../../engine/sql/exchange/README.md#distributed-sql-on-pinned-tables)
supports exact distinct counts, ordered keys, repeated or distinct
inner-join matches, pair counts and ranking by pair count. Each side can
independently use `cell_id` or `value_count`. `JOIN u` requires a second
version via `--right-pin`. Pass `--distributed-sql --reducers 4` or
`--distributed-sql --reducers 2` with the native directory. The
[first comparison](../results/platforms/relations.md) measures the cost
of returning every key.

The [staged queries](../results/platforms/rounds.md) keep a bounded
manifest. `--stage-tasks` sets the maximum active task count (1–1,024,
default 256). Reducers keep sorted counts until the final step, including
keys that fall outside a batch's top ten. `--peer-timeout-s` sets the
overall time budget (1–86,400 seconds, default 180). For longer jobs
check `--data-mib`, `--reads`, `--index-mib` and `--index-gets` too.
The [protocol](../../engine/sql/exchange/README.md#running-past-1024-tasks)
describes the separate byte limits. For large sets of distinct keys,
the [local disk option](../../engine/sql/exchange/README.md#using-a-private-disk-for-a-large-number-of-keys)
uses temporary files on each worker and the coordinator. Its
[measurements](../results/platforms/spill.md) distinguish Linux block I/O
from object requests and durable recovery writes.

If a reachable peer reports a missing generation, `--peer-replay`
permits one full restart against the same pins. Prior usage still counts
toward the same budgets. No remote checkpoints are written. The shared
pool and attached-disk coordinator below use separate modes. By default
dedicated peer jobs still use all four slots throughout the query.

### Changing the reader count during a query

Use the [admission and retirement protocol](MEMBERSHIP.md) for a dedicated
Linux TLS job. An external controller, such as a Kubernetes operator, owns
replica counts. ZeroDuck can accept new readers and stop assigning work to
retiring ones within four configured slots. Merge owners remain pinned.
There is no Kubernetes controller or live EKS or Lambda deployment in this
experiment. The worker path remains read-only against the object store.

The optional `--auto-batch` switch packs work in projection order. It targets
eight GETs and eight MiB per task, with at most eight source files.
`--batch-gets`, `--batch-mib` and `--batch-files` adjust those values.
One indivisible file can exceed the first two targets. The file count,
staging, query, partial-result and transfer limits are still enforced.
The default remains four files per task. The setting is for indexed
direct reads and cannot be combined with a coordinator checkpoint.

For long single-input jobs only, `--retry-reader` can replace one lost
reader's unmerged results from the original snapshot. The coordinator
keeps up to eight MiB of descriptors in RAM. The normal merge files
stay on the surviving reducers' temporary disks. This adds no durable
recovery journal. The query fails on lost owners, conflicting results
or insufficient retry budget.

```sh
dir=.build/platforms/lab
sql='SELECT cell_id,COUNT(*) n FROM t WHERE feature_id=7 GROUP BY 1 ORDER BY 2 DESC,1 LIMIT 1'
./zeroduck --worker-pool "$dir/lambda.json" --pin "$dir/pin1/ticket" --stats -q "$sql"
# 42,48
./zeroduck --worker-pool "$dir/pod.json" --pin "$dir/pin2/ticket" --stats \
  --readers auto --deadline-ms 350 --max-calls 32 --max-inflight-mib 16 -q "$sql"
# 11,200
```

The Mac launcher uses the existing Apple VM for the planner and gatherer.
The packaged Linux ARM64 coordinator runs them directly. ZeroLang binds
SQL, selects ranges, decodes Parquet, filters, groups, spills, merges and
ranks. Python walks pages, signs GETs, dispatches attempts, verifies replies,
runs the scheduler and optionally journals locally. DuckDB is a benchmark
control. The standalone worker and driver images omit its executable.

`--stats` emits one JSON object on stderr. The coordinator validates the
whole result before copying CSV to stdout. A lost reply can retry. A
failed query emits no successful result. The client must also check exit
status, since a broken output pipe can interrupt delivery of a verified CSV.

### Recovery on the same disk

By default a coordinator crash requires a new query. To reuse confirmed
batches, opt into a private directory on a retained volume. The caller
restarts the process. Keep the old snapshot available. Starting a new job
requires a fresh directory and leaves private state until the caller removes it.

```sh
job=$(mktemp -d .build/platforms/restart.XXXXXXXX)/checkpoint
./zeroduck --worker-pool "$dir/lambda.json" --pin "$dir/pin1/ticket" \
  --readers 2 --checkpoint-dir "$job" -q "$sql"
./zeroduck --worker-pool "$dir/pod.json" --resume "$job" --stats
```

Resume uses the original pin, query, binary identities, fixed width and
attempt ledger. Use a compatible pool with at least that many slots.
Automatic sizing and new scheduling budgets are rejected for disk jobs.
The optional whole-pool budget below has a separate lifetime. The
[older object-checkpoint experiment](../elastic/README.md) is separate.

To restart automatically after a **child process** is killed, use the
native Linux ARM64 coordinator with a fresh checkpoint and a fixed width.
This example assumes the packaged driver with a writable private volume.

```sh
/var/lang/bin/python -B /var/task/pool_cli.py --native-dir /var/task \
  --worker-pool "$config" --pin "$pin" --stats --readers 2 \
  --checkpoint-dir /retained/job-001 --restart-limit 1 -q "$sql"
```

[The supervisor](supervise.py) retries only a SIGKILL, up to the requested
limit of one to three restarts. It requires a valid durable head and
exclusive access to the same filesystem. It stages the result in a
private temporary file and checks its size and digest before delivery.
A failed attempt cannot output a CSV prefix. Keep space for another
result up to `--result-mib` in addition to the journal and disk reserve.
A dead supervisor or machine still needs an external restart.

Supervised jobs charge index GETs before send across all attempts and
replays. A stale counter cannot reuse the previous reservation for
another read of the same size. If a disk sync fails, no index request
can be sent with that counter. Reopen the job on an intact volume
before proceeding. Parquet reservations already survive with the job journal.
`--stats` reports their combined `reserved_storage_bytes` and
`reserved_storage_gets`. These include failed attempts. An interruption
before send can use up the allowance. Existing manual checkpoints
continue to use per-process index limits.

## How the scheduler works

1. [The coordinator](../elastic/query_job.py) materializes at most
   `min(2 × configured readers, 16)` tasks in the current window. It never
   makes a second pass to count future matches. A verified index miss needs
   zero worker calls. Repeated references to one file have distinct ordinals.
2. [The sizing policy](sizing.py) estimates the next wave at each available
   width from 1 to 16. It accounts for range sizes and counts, signing, queue
   age, cold capacity, shared bandwidth and an estimated merge. Optional
   configuration field `profile` accepts the fields of `Profile`. The lab
   [calibration](design.py) uses a separate input and a different profile
   for each engine. Query names and literal values are absent from the model.
3. A fixed setting is an upper bound. The default is four or the available
   slots, whichever is smaller. `--readers auto` selects the least estimated
   worker time meeting `--deadline-ms`. Without a target it considers plans
   within 10% of the fastest estimate. When a target looks unreachable it
   chooses the fastest plan and records the miss prediction. The deadline
   is advisory. Later waves, contention and result size can change the answer.
4. [The transport](endpoints.py) signs the GETs after acquiring a slot.
   Every grant binds the object path, ETag and exact byte interval. It lasts
   240 seconds. The [reader](ranged.py) requires a 206 reply, content range,
   exact length and matching ETag. The underlying worker checks group digests.
   A reply must match the task, attempt, worker image, size and digest.
   The coordinator merges complete counts before applying the global limit.

| Control | Scope |
|---|---|
| `--max-calls` | Per query, 65,536 by default. Counts attempts including losses. |
| `--max-inflight-mib` | 256 MiB of assigned Parquet ranges by default. A single oversized task fails. |
| `--worker-budget-ms` | Optional wall-time allowance summed over attempts, including waits. Reserve before dispatch, charge lost attempts the full reservation and round successful calls up to milliseconds. This does not bound the provider bill. |
| `--reads` and `--data-mib` | Default 65,536 Parquet requests and 8,192 MiB. `--index-gets` and `--index-mib` separately allow 16,384 GETs and 256 MiB. |
| Messages | 3,000,000 request bytes and 5,900,000 reply bytes including JSON and base64. This leaves room below the [synchronous Lambda limit](https://docs.aws.amazon.com/lambda/latest/api/API_Invoke.html). Oversized frames fail. |
| Worker and result | Four occurrences per task by default, up to eight. Three attempts by default. Up to 320 MiB local staging and scratch reservation per attempt, 48 MiB spill allowance, 8 MiB decoded partial, 64 MiB CSV by default. Encoded size can fail first. |

These allowances bound selected resources. Physical memory, wait time,
CPU cost, retries already running remotely and storage retention require
their own controls. A worker pool accepts trusted endpoints, trusted
Parquet and a trusted publisher. No mechanism here proves a worker
computed a truthful result for malicious inputs.

### Sharing capacity across queries

[SharedPool](shared.py) is a synchronous Python API for a single Linux
coordinator process. Share one instance across request threads. Separate
CLI processes each own a pool. Queries have separate pins, output
streams, planners, merge processes and task identities. See
[the concurrent driver](lab_session.py) for a complete local example.

```python
from pathlib import Path
from pool_cli import config
from query_job import Installed, definition
from r2_pages import read_ticket
from shared import SharedPool

cfg = config(Path("pool.json"))
installed = Installed(Path("/var/task"))  # immutable coordinator image
pool = SharedPool(
    cfg,
    active=4,
    queued=16,
    max_inflight_bytes=64 << 20,
    max_calls=65536,
    max_bytes=1 << 40,
    hold_uncertain=True,
)


def answer(pin_path, sql, output):
    spec = definition(read_ticket(pin_path), sql, readers=pool.width, codec="zlib1")
    return pool.execute(
        spec,
        installed=installed,
        scratch=Path("/tmp"),
        output=output,
        schedule={"fixed": min(4, pool.width)},
    )
```

Admission defaults to first come, first served. The scheduler lends free slots to
ready queries in turn. A lone query can use all slots. Shared accounting
charges index GETs and assigned data GETs before work. A token bucket
can pace data assignments with `data_bytes_s`, with an initial burst up
to `max_inflight_bytes`. Index concurrency is separately bounded per query.
Shared cumulative limits last until the pool is retired. The optional
ledger below extends the limits across owners on the same volume.
Independent pools do not share this budget.

Two experimental choices are available separately in this API.

* `SharedPool(..., max_bypasses=2)` lets a waiting request with an
  earlier deadline pass an older one. Each older request can be passed
  at most twice. Ties retain arrival order. This cannot pause a running
  query or guarantee a deadline. Set zero for the default ordering.
* `pool.execute(..., schedule={"deadline_ms": 500}, balance=True)`
  shares predicted bandwidth and slots among admitted queries on each
  wave. It estimates the next wave only. It uses the ordinary hard
  limits and rejects a simultaneous fixed width. A deadline includes
  queue time and is advisory. Pool size stays fixed.

A timeout leaves uncertainty. By default a slot returns to the pool
with a cooldown and the attempt stays charged. With `hold_uncertain=True`,
the slot and its range allowance remain reserved unless confirmed below.
Retries use remaining capacity. If none is available the query fails.
Creating a replacement pool while old work could still run breaks this
stronger combined limit. See [the finite model](../../verification/scatter/README.md#shared-capacity).

### Keep a read budget across process restarts

Use [`SharedPool.retained`](shared.py) in the Linux coordinator API
when the replacement process must honor the same limits. A new pool
requires a new directory. Reopen the existing directory explicitly after
a restart. The config, order of endpoints and accounting limits must
match. The default API and the single-query CLI keep pool counters in
memory. Only the coordinator needs the private retained disk.

```python
from pathlib import Path
from pool_cli import config
from query_job import Installed, definition
from r2_pages import read_ticket
from shared import SharedPool

cfg = config(Path("pool.json"))
installed = Installed(Path("/var/task"))
spec = definition(
    read_ticket(Path("ticket")),
    "SELECT COUNT(*) FROM t WHERE feature_id=7",
    readers=len(cfg["workers"]),
    codec="zlib1",
)


def open_pool(config, *, restart):
    return SharedPool.retained(
        config,
        Path("/mnt/retained/reads"),
        resume=restart,
        max_calls=10000,
        max_gets=250000,
        max_bytes=32 << 30,
        max_inflight_bytes=64 << 20,
    )


# Create with restart=False. On replacement set restart=True.
# Use one context for the lifetime of the pool and join its callers
# before closing the context.
with open_pool(cfg, restart=False) as pool:
    row = pool.execute(spec, installed=installed, scratch=Path("/tmp"))
    totals = pool.summary()
```

The [ledger](pool_budget.py) saves an immutable contract and a small
checksummed file containing cumulative calls, GETs, bytes and the range
size assigned to each occupied slot. An exclusive POSIX lock fences
other processes using the same directory. A new head replaces the old
one atomically after syncing the file. The coordinator syncs the directory
before allowing any newly reserved GET or dispatch. Changes arriving
during a sync can share the next one. A confirmed reply frees its slot
after a durable update. A sync failure blocks further dispatch until a
new owner reopens the directory.

On restart, all recorded busy slots are held. A crash just before send
can consume a reservation even if the read never happened. A timeout or
crash after a worker finished can also leave its slot unavailable. If all
slots are held, only queries needing no workers can finish. A rate limiter
starts with no accumulated credit on restart. These deliberate limits
avoid double spending. They can make the pool unusable.

The [restart study](../results/platforms/README.md#what-survives-a-restart)
measures this trade-off. The file quota is 1 MiB, including interrupted
updates, with a separate 1 GiB free-space reserve. Keep an intact, trusted
local filesystem. Replacing or rolling back the disk, creating another
pool, or deploying independent coordinators with separate volumes defeats
the shared limit. There is no fencing across different disks, automatic
provider cancellation, or monetary cap. To recover a query's partials use
the separate [job checkpoint](#recovery-on-the-same-disk) facility.

### Release a slot after a lost acknowledgement

For a trusted synchronous pod endpoint per slot, enable
`confirm_finished=True` on a new retained pool, or together with
`hold_uncertain=True` on an in-memory pool. Reopen with identical
settings. Call `pool.reconcile(timeout=5)` after a lost reply or restart.
This checks each held ticket at most once within a shared time budget.
The returned counters describe the number of probes, confirmed releases
and known message body bytes.

Only the worker that finished the exact attempt can confirm it. The
authenticated `POST /finished` path carries a random ticket. It cannot
publish a result or refund any read. A worker retains at most 256 recent
completions in RAM. A negative or missing reply leaves capacity reserved.
Use a transport without automatic POST retries. The [model and
assumptions](../../verification/scatter/README.md#confirming-completion-after-a-lost-reply)
explain the risk of redelivery. Lambda and provider cancellation remain
outside this protocol.

## Start a local lab

The recorded host used Apple Silicon, Docker Desktop, a local
`kubectl`, `uv`, and the [workspace toolchain](../../workspace/README.md#reproduce-a-run).
Prepare the [Apple guest](../remote_stream/README.md#prepare-a-research-node)
for the Mac coordinator and the pinned DuckDB CLI. Run these commands at
the repository root in a fresh Bash shell. Port 54389 must be free on
loopback. The tool installer checks for 24 GiB of free disk plus 6 GiB for
setup. Check Docker's own volume too. The install uses the network for
pinned tools and images. It does not need an AWS account.

```bash
set -e
df -h .
bash engine/sql/remote/build.sh --check
bash engine/sql/scatter/build.sh --check
.venv/bin/python -B benchmarks/remote_stream/witness.py
bash benchmarks/platforms/install-lab.sh
source benchmarks/platforms/env.sh
lab_python() { .venv/bin/python -B "benchmarks/platforms/$1.py" "${@:2}"; }
.venv/bin/python -B - <<'PY'
from tempfile import TemporaryDirectory
from fleet import WORK, prepare
from pathlib import Path
WORK.mkdir(exist_ok=True, parents=True)
with TemporaryDirectory(dir=WORK) as scratch:
    prepare(Path(scratch) / "stage")
PY
lab_python laboratory start
lab_python lab build
lab_python lab lambda 4
lab_python lab pod 4
lab_python fixtures_lab
lab_python population
```

Use the [example queries](#try-an-indexed-read), then run
`lab_python laboratory stop` or continue the comparison below.
The bootstrap checks digests because the AWS Emulator LTS URL moves.
If the digest changes, review the release before updating the pin. The
lab creates its own loopback kubeconfig, networks, temporary credentials
and synthetic bucket. Work stays under `.build/platforms`. The emulator
stores no production data. When testing, use only one coordinator per
local RIE slot. The Mac adapters use file locks and the native lab leases
the whole selected set. The local fault barrier is specific to the
benchmark pod. Keep it out of deployed images.

### Lightweight local comparisons on a Mac

Native regression tests use the [existing Apple guest](../vm/guests.sh).
The isolated comparison harness uses Docker for private networking,
independent CPU and memory limits, separate volumes and Linux counters.
Keep only one group of workers alive at a time. For S18 mirror trials,
use `laboratory.py start --mirror-only` in the sourced environment in
place of the general lab startup. This creates only an internal network.
No emulator, Kubernetes node or published port is needed. The local
mirror checks range grants structurally with a disposable identity.
The setup cannot be used to validate cloud credentials.

**One dataset per lab.** The [loader](mirror_volume.py) creates a Docker
named volume on first use. A short-lived Linux process with networking
disabled writes the selected Parquet files and index pages before the
query timer starts. It walks only the pinned snapshots, verifies sizes
and SHA-256 digests and links identical content across runs. Original
Mac inputs are preserved. Existing fixtures therefore cost one extra
temporary local copy of the selected objects. New two-row files can go
straight from memory to Linux with no Mac fixture tree.

The loader exits before the HTTPS mirror starts. Only that service mounts
the dataset, read-only. The coordinator and workers fetch ranges through
the private network. Each process can have a separate Linux spill volume.
Setup, temporary SQL spills and optional local recovery all have separate
costs. None requires a query-time object upload. For the older Mac control
set `ZERODUCK_LAB_STORAGE=bind` on the trial command. This is also
useful for a single selective query on a large existing snapshot. It
avoids staging all 3.60 GB for the original 45-file fixture. The explicit
`mirror_trials run` command takes the desired placement as an argument.
No other target, including direct R2, uses this volume.

The loader reserves space before accepting each batch of up to 128 objects.
Each setup process has one CPU and a 128 MiB memory cap. A long import
rotates to a new process after at most 16,384 references. The previous
process exits and confirms its totals before the next starts. All use
the same volume and reservation. This also limits the files whose
directory and inode cache can accumulate in one loader's memory group.
Linux can retain reclaimable metadata in the VM beyond each session.
The lab limit is 12 GiB including estimated metadata and block rounding.
Keep 24 GiB free on the host and 1 GiB inside Linux, plus the five private
disk allowances when enabled. The estimates guard setup, while the guest
filesystem enforces actual free space. A failed transfer may consume a
reservation. A later import checks every reused file. Starting a fresh
lab resets the allowance after cleanup. The lab lock prevents a second
writer or teardown while measurements are running.

The [disk comparison](../results/platforms/spill.md#reproduce) runs
five compute processes at 1 CPU and 256 MiB each plus a mirror at
2 CPUs and 512 MiB. The combined container ceilings are 7 CPUs and
1.75 GiB, excluding the Linux VM, Docker and Mac processes. Containers
and private spill volumes close after each study. The optional
`external_trials.py --guard-host` check refuses to start the next
query if the one-minute load reaches twice the logical CPU count
or macOS reports memory pressure. It leaves the completed rows on
disk as a partial series. With `--cooldown-s 10`, each new query in the
same series waits ten seconds outside its timer. After a warning, it
allows up to one additional minute for pressure to clear. A critical
reading ends the series. Timing comparisons require a complete run.
After experiments, run `lab_python laboratory stop` to remove the lab's
network and its checked mirror volume. Leave shared VM settings alone.

### Reproduce the storage comparison

After the tool and reader setup above, source `env.sh` and define
`lab_python` as shown there. Run in a fresh lab. The generated case
uses the [publisher environment](../remote_stream/README.md) for its
PyArrow generator and the checked-in [physical reference](../results/platforms/rounds-files.json).
No Iceberg table or Mac dataset is created by this case.

```bash
export PYTHONPATH="$PYTHONPATH:$PWD/.build/census/iceberg-site:$PWD/.build/census/python:$PWD/benchmarks/census"
lab_python laboratory start --mirror-only
out=$(mktemp -d .build/platforms/mirror-trial.XXXXXXXX)
lab_python mirror_trials run 4097 volume "$out/generated.json.gz"
lab_python mirror_trials audit "$out/generated.json.gz"
# Optional. Check the intermediate size without running SQL.
lab_python mirror_trials stage 40970 "$out/medium.json" --wait-host-s 300
# Use a separate, empty lab for a completely cold large run.
lab_python mirror_trials stage 409700 "$out/large.json" --wait-host-s 300
lab_python laboratory stop
```

For the storage comparison, use the existing S18 Iceberg fixtures from
the [staged trials](../results/platforms/rounds.md). In an active lab
run the following before stopping it. For `cells` first run
`lab_python direct_fixture` to validate the local CELLxGENE originals.

```bash
lab_python mirror_trials run tiny volume "$out/linux.json.gz"
lab_python mirror_trials run tiny bind "$out/mac.json.gz" --reverse
lab_python mirror_trials audit "$out/linux.json.gz" "$out/mac.json.gz"
```

The optional setup reports the bytes of new files and their allocated
Linux blocks separately. Generating 409,700 files can occupy about
1.7 GB of file blocks plus directory metadata, even though each Parquet
file holds only two rows. Existing content in the same volume can be reused.
For setup only, `--wait-host-s` extends the pause on a host warning
from 60 to at most 300 seconds in steps of five. The loader checks again
between batches on long imports. Critical pressure always ends the run.
The [comparison](../results/platforms/mirror.md) separates loading from
query timing and [Mac notification delay](../results/platforms/mirror.md#mac-file-notifications).
The generator builds a different index tree, so compare
storage placements only on matching cases. A pressure stop leaves partial
rows outside the accepted archive. The host limits apply to both engines.

### Reproduce the direct worker tests

**Audit the saved results anywhere with Python 3.11+.** This uses the
reviewed, anonymized receipts. It never opens a network connection.
The [cross-check](compute_results.py) rejects missing local trials,
repeated invocation IDs, changes to the same query's plan or traffic,
and differing partial results within either engine. It permits a
separate direct R2 receipt once that trial is available.

```sh
python3 -B -S benchmarks/platforms/compute_results.py --check-dashboard
python3 -B -S benchmarks/platforms/compute_results.py --summary
python3 -B -S benchmarks/platforms/test_evidence.py
```

**For a fresh lab**, use the tools, binaries, schema witness and DuckDB
CLI from the setup above. Stop before starting a lab. The small restart
tests use synthetic data in the local AWS emulator. The larger study
also requires the research machine's [existing CELLxGENE
capture](../remote_stream/README.md#small-physical-iceberg-snapshot),
including the immutable local files, reviewed pin, reference and
`source2/verified.sqlite`. Reuse that capture. Rebuilding a different
snapshot or binary needs a new reference and an explicit review of the
expected identities. The repository does not contain the private pin.

Run one timing study at a time. For reproducible latency use an idle
dedicated host. The paired bandwidth and queue trials log host-wide
one-minute load averages and free space before each block, outside the
measured query. Neither signal selects or drops samples.

```bash
set -e
source benchmarks/platforms/env.sh
export PYTHONPATH="$PYTHONPATH:$PWD/.build/census/iceberg-site:$PWD/.build/census/python"
lab_python() { .venv/bin/python -B "benchmarks/platforms/$1.py" "${@:2}"; }
lab_python check_direct_sdk
lab_python laboratory start --lambda-only
out=.build/platforms/lab
.venv/bin/python -B -c 'from fixtures_lab import small; small()'
lab_python confirm_trials "$out/confirm.json.gz"
lab_python boundary_trials "$out/boundaries.json.gz"
lab_python rewrite_trials "$out/rewrite-drills.json.gz"

# Repeat the recovery checks in new containers after changing the counter.
lab_python confirm_trials "$out/confirm-repeat.json.gz"
lab_python boundary_trials "$out/boundaries-repeat.json.gz"
lab_python rewrite_trials "$out/rewrite-repeat.json.gz"

lab_python direct_fixture
for mode in local delay shared; do
  lab_python direct_trials "$mode" "$out/direct-$mode.json.gz"
done
lab_python link_trials "$out/links.json.gz"

# Optional independent offline check of all 15 reference answers.
lab_python mix_reference
cmp "$out/mix-reference.json" benchmarks/results/platforms/mix-reference.json
for mode in local shared; do
  lab_python mix_trials "$mode" "$out/mix-$mode.json.gz"
  lab_python admission_trials "$mode" "$out/admit-$mode.json.gz"
done
lab_python laboratory stop
```

The [SDK preflight](check_direct_sdk.py) checks six signed index and
Parquet requests with synthetic settings. It uses the coordinator's
signer and worker request decoder, blocks DNS and connections and
supplies a simulated response. Only the optional live run can establish
that the provider accepts the requests.

The lab flag skips Kubernetes. The comparison uses direct HTTPS
workers even in this configuration. [The mirror](mirror_server.py) checks
paths, range bounds, ETags and signed header names. It does not validate
the signature. The default [volume](#lightweight-local-comparisons-on-a-mac)
stages a single local copy of the 3.60 GB source for the lab. Only the
fixture service mounts it during queries, read-only. The [rewrite
drill](rewrite_source.py) uses PyIceberg 0.12.0 with a local SQL catalog.
Fixture publication runs separately from the read-only queries. Timed
mixes use the **saved** calibration and references, so a new run cannot
silently tune the scheduler on its own measurements. The recorder refuses
to replace a receipt. A file ending in `.unverified.gz` needs investigation.

**Optional live run.** With a fresh lab running, the direct R2 path
uses an existing private pin and a bucket-scoped [Object Read only
S3 key](https://developers.cloudflare.com/r2/api/tokens/). On the host
set the two variables in the deployment section below or put one
`NAME=value` pair per line in `.build/remote-stream/direct.env` with
mode 0600. Set `ZERODUCK_R2_ACCOUNT_ID` there too if the account is
ambiguous. Keep the file out of Git. The coordinator receives the key
over a private pipe. Workers only see short-lived range grants.

```sh
lab_python direct_trials r2 "$out/direct-r2.json.gz"
```

That command runs three repetitions of three indexed queries at three
widths for two engines. With no retries this is 990 GETs and 1.87 GB of
response bodies. It has no upload, scan or deployment step. It makes
real storage requests. Keep it separate from local timing sweeps.

### Replay the million-group comparison

The [S19 study](../results/platforms/README.md#s19-equal-resource-limits)
compares two one-thread SQL engines in the **same Linux containers**.
The coordinator and four workers can each use one CPU and 256 MiB with
swap disabled. Each gets 340 MiB of tmpfs, charged to its memory budget.
ZeroDuck and DuckDB both receive a 48 MiB spill allowance per SQL stage.
The driver checks the live limits before warm-up and after the timed
blocks. The original Mac route is a diagnostic only. No cloud access
or Kubernetes cluster is needed.

Start with the tools, binaries, witness files and local DuckDB copy from
the setup above, before starting any lab. Use a fresh lab directory.

```bash
set -e
source benchmarks/platforms/env.sh
lab_python() { .venv/bin/python -B "benchmarks/platforms/$1.py" "${@:2}"; }
lab_python laboratory start --lambda-only
lab_python lab build
.venv/bin/python -B -c 'import native_lab, fixtures_lab; native_lab.build(); fixtures_lab.extra()'
lab_python lab lambda 4 --uniform
out=.build/platforms/lab
lab_python merge_trials --check-spill
lab_python merge_trials "$out/merge-uniform.json.gz" --uniform

# Vary coordinator memory separately with the larger worker profile.
lab_python lab stop-lambda 4
lab_python lab lambda 4
lab_python merge_trials "$out/merge-linux.json.gz" --memory 960
lab_python merge_trials "$out/merge-tight.json.gz" --memory 256
lab_python merge_trials "$out/merge-bridge.json.gz" --bridge --repeats 10
lab_python merge_pipe "$out/merge-pipe.json"
lab_python laboratory stop
```

The last step retains a private results directory and removes the local
runtime credentials. Use `lab_python laboratory stop` after an interrupted
trial too. The [offline audit](merge_evidence.py) verifies coverage,
worker replies, budgets, complete ordered answers and all six settings
in each block. `python3 -B -S benchmarks/platforms/merge_evidence.py`
prints the archived figures. `python3 workspace/check.py pool-controls`
tests damaged receipts, changed limits and dashboard drift.

### Reproduce the comparisons

Use one terminal. The following steps assume a fresh prepared lab.
The burst campaign replaces the local emulators. Some trials stop pods
or the local test coordinator on purpose. Save the first cluster's receipt
path before stopping it.

```bash
lab_python trials
lab_python disruption
lab_python burst
lab_python heldout
lab_python lab pod 4
lab_python native_lab --build
lab_python budget_trials --capture "$ZD_PLATFORM_ROOT/ledger-new.json.gz"
lab_python heldout --native
lab_python heldout --native --pod
lab_python mixed
for width in 2048 512 128; do lab_python directory_lab --width "$width"; done
lab_python package_test
lab_python invoke_test
first="$ZD_PLATFORM_ROOT/finished-$(cat "$ZD_PLATFORM_ROOT/lab/id")"
lab_python laboratory stop
```

The separate node test uses two local Kubernetes worker containers and
one control-plane container. It stops one verified test worker at a time,
then restarts it. Neither it nor the first cluster uses managed EKS.

```bash
lab_python laboratory start --multinode
lab_python lab build
lab_python lab lambda 2
lab_python lab pod 2
.venv/bin/python -B -c 'from fixtures_lab import small; small()'
lab_python native_lab --build
lab_python node_loss
lab_python node_loss --stop-lab-node
lab_python node_loss
lab_python evidence --single-node "$first" --capture "$ZD_PLATFORM_ROOT/review-new"
lab_python laboratory stop
```

The budget experiment runs 896 checked comparisons. Use a different
`--capture` path to repeat it. The harness creates a private, anonymous Linux volume for
the coordinator only. Docker removes it when the container exits.
The stop command checks local identities and keeps private receipts.
Docker images are reusable. The [offline audit](evidence.py) reads the
committed sanitized archive with only Python's standard library.

```sh
python3 -B -S benchmarks/platforms/evidence.py --check-dashboard
python3 -B -S benchmarks/platforms/test_pool.py
python3 -B -S benchmarks/platforms/test_shared.py
python3 -B -S benchmarks/platforms/test_budget.py
python3 -B -S benchmarks/platforms/budget_trials.py --check-dashboard
python3 -B -S benchmarks/platforms/test_evidence.py
```

## Deployment boundary

Build a new ZIP or Docker contexts from the prepared binaries. The
worker ZIP includes the ARM64 executable and Python sources. The runtime,
DuckDB executable, data, control-plane credentials and benchmark barriers
are excluded. The command refuses to overwrite an existing output.

```sh
source benchmarks/platforms/env.sh
.venv/bin/python -B benchmarks/platforms/bundle.py .build/platforms/worker.zip
.venv/bin/python -B benchmarks/platforms/bundle.py --docker .build/platforms/reader
.venv/bin/python -B benchmarks/platforms/bundle.py --coordinator .build/platforms/driver
```

The Lambda handler is `remote_worker.handler`. A pod can launch
`/var/lang/bin/python -B /var/task/pod.py` with a private, authenticated
service and a TLS terminator. Supply the trusted origin JSON via
`ZD_ORIGIN` and the pod's 64-hex bearer token via `ZD_WORKER_TOKEN`.
The pod exposes `/ready`, `/task` and the authenticated completion
check at `/finished`. It stops accepting work on
termination. Keep `ZD_CONTROLS` unset. The Python HTTP adapter is for
a trusted service network. The coordinator needs a protected config and
its own access to the input store. Paths are relative to the config file.

A hosted configuration would use a numbered [Lambda function version](https://docs.aws.amazon.com/boto3/latest/reference/services/lambda/client/invoke.html)
or a protected pod endpoint per slot. Each entry below represents one
slot. A repeated service URL can select a different pod each time.

```json
{
  "origin": {
    "mode": "R2",
    "authority": "<account-id>.r2.cloudflarestorage.com",
    "bucket": "<private-bucket>"
  },
  "workers": [
    {"function_arn": "arn:aws:lambda:us-east-1:123456789012:function:zeroduck:7"},
    {"url": "https://reader.example.invalid/task", "token_file": "reader-token"}
  ]
}
```

This example is illustrative and has no live deployment. R2 signing
requires explicit `ZERODUCK_R2_S3_ID` and `ZERODUCK_R2_S3_SECRET` on
the coordinator. Use read-only credentials scoped to the intended bucket.
The managed Invoke adapter would use the coordinator's AWS SDK identity
and check the executed version. The local SDK replay uses unsigned
loopback requests. No managed AWS endpoint was exercised. The tests
cover normal and failed messages under controlled inputs. They cannot
establish IAM policy, exact provider request semantics, isolation under
hostile input, node provisioning time, or the cost of running this in a region.
