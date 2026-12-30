# Indexed queries on a worker pool

[Measurements](../results/platforms/README.md) · [Protocol checks](../../verification/scatter/README.md#shared-capacity) · [Research roadmap](../../ROADMAP.json)

The coordinator reads the index for an immutable snapshot. A task contains
a small set of projected row groups and short-lived permission to fetch
its exact byte ranges. The worker reads Parquet from the object store
and returns one compressed partial result directly. **Index and data
objects are read-only during queries.** Publishing fixtures is a separate
step. Neither the Lambda worker nor the pod needs a shared directory.

The same ARM64 program runs in the [AWS Lambda Runtime Interface Emulator](https://github.com/aws/aws-lambda-runtime-interface-emulator)
and in Kubernetes pods. The tests used the [Amazon EKS Distro](https://aws.amazon.com/eks/eks-distro/)
node image in the [EKS Anywhere release bundle](https://anywhere-assets.eks.amazonaws.com/releases/bundles/134/manifest.yaml)
with [kind](https://kind.sigs.k8s.io/). All ran on one Mac. The store was
the S3 API of [AWS Emulator](https://docs.aws.amazon.com/emulator/latest/userguide/what-is-service.html).
It is intended for development. These timings describe the local setup.
The earlier [private R2 measurements](../results/elastic/README.md) used
a Mac relay. Direct access to R2 from a hosted worker, managed Lambda,
managed EKS, IAM and provider billing still require separate tests.

## Try an indexed read

Use a [prepared lab](#start-a-local-lab) or configure [your own endpoints](#deployment-boundary).
Put `--worker-pool` first. One trusted ZDR1 pin selects one table version.
The SQL subset accepts a single integer equality on `feature_id` and
`COUNT(*)`, `SUM(value_count)`, both, or counts grouped by `cell_id`.
The full local SQL reader has broader coverage.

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

Admission is first come, first served. The scheduler lends free slots to
ready queries in turn. A lone query can use all slots. Shared accounting
charges index GETs and assigned data GETs before work. A token bucket
can pace data assignments with `data_bytes_s`, with an initial burst up
to `max_inflight_bytes`. Index concurrency is separately bounded per query.
Shared cumulative limits last until the pool is retired. No durable
cross-process cost ledger or provider-wide bandwidth guarantee exists.

A timeout leaves uncertainty. By default a slot returns to the pool
with a cooldown and the attempt stays charged. With `hold_uncertain=True`,
the slot and its range allowance remain reserved for the pool's lifetime.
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
The pod exposes `/ready` and `/task`. It stops accepting work on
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
