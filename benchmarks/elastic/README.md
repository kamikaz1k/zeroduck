# Read a private R2 snapshot with isolated local workers

[Results and individual trials](../results/elastic/README.md) · [Recovery checks](../../verification/scatter/README.md#recovery-model) · [Roadmap S14 and S12](../../TPCH-PB-PLAN.md#s12-scattergather-queries-across-readers)

**Ordinary queries issue zero R2 writes.** A coordinator on one Mac
uses an existing index to assign Parquet ranges to isolated Linux VMs.
Replies travel over local pipes. The coordinator merges them into one
answer. Only index generation and data publication need write access to
the input table. The CLI provides three ways to handle a lost coordinator.

| Choice | Where completed work lives | If the coordinator stops | R2 requests on the four-worker CELLxGENE top ten |
|---|---|---|---|
| Default | Temporary merge files | Run the query again | 48 GET, 0 PUT |
| `--checkpoint-dir NEW_DIR` | Coordinator's disk | Reopen the same directory | 48 GET, 0 PUT |
| Earlier experiment, `--r2-checkpoints --worker-job NEW_FILE` | R2 under a separate prefix | Restart with a saved job ID and access to its objects | 72 GET, 33 PUT |

These are observed requests for **one query**. A retry can add reads.
A worker dying is a separate event. The live coordinator can reassign a
lost batch in all three modes. No mode automatically starts a replacement
coordinator, changes storage policy on failure or promises exactly-once
delivery to a client.

The [separate worker pool](../platforms/README.md) uses the same coordinator
and task contracts with direct range downloads. The [local Lambda emulator
and EKS Distro tests](../results/platforms/README.md) used emulated storage
and a shared queue. The R2 measurements here all used the Mac relay.

## Run a query

Use a [prepared Mac research node](../remote_stream/README.md#prepare-a-research-node),
the [ARM64 worker runtime and packed binaries](../scatter/README.md#try-the-small-example)
and a cached `rust:1.90-slim-bookworm` Apple Container image. The VM needs
the same read-only `/inputs` and `/scripts` mounts as the single reader.
Set `ZERODUCK_R2_BUCKET` to the private study bucket and `PIN` to a trusted
ZDR1 R2 receipt. Wrangler uses the existing host login. The GET-only
[binding](read.mjs) restricts the operations performed by this software.
The test did not replace the host's credentials with a read-only account.

```bash
sql='SELECT cell_id,COUNT(*) n FROM t WHERE feature_id=2085 GROUP BY 1 ORDER BY 2 DESC,1 LIMIT 10'
./zeroduck --r2-pin "$PIN" --plan-only -q "$sql"
./zeroduck --r2-pin "$PIN" --readers 4 --stats -q "$sql"
```

Omit `--readers` and all worker options to use the [single reader](../remote_stream/README.md).
It already overlaps downloads. The worker path accepts the same narrow
aggregate subset on a prepared snapshot with one integer `feature_id`
equality. Use `--plan-only --scan` to estimate an all-range comparison
from the inventory. Both preview modes disable data reads. They still
fetch index pages and enforce the configured limits. Prefer a retained
baseline for large inventories. Without `--plan-only`, `--scan` actually
reads every group and is reserved for diagnosing a specific anomaly.

## Optional process restart

Choose a new directory on a trusted private local volume that will survive
a restart. Only the coordinator needs access. Keep the original snapshot
and binary versions available. The second command can follow a crash after
initialization or replay a completed result.

```bash
mkdir -p .build/elastic
work=$(mktemp -d .build/elastic/query.XXXXXXXX)
./zeroduck --r2-pin "$PIN" --readers 4 --checkpoint-dir "$work/job" --stats -q "$sql"
./zeroduck --resume-job "$work/job" --stats
```

[Attached storage](attached.py) takes a nonblocking exclusive lock on a
stable file for the life of the coordinator. It stores the job definition,
partial bytes and receipt pages before replacing the head by atomic rename.
Each replacement syncs the file and directory. A second process cannot take
over while that lock is held. On restart the new owner checks the files,
replans the same pin and replays the confirmed prefix into a fresh merge.
A batch present on disk but absent from that prefix must run again. The
same rule applies if a worker fails before its acknowledgement arrives.

A crash before the initial job and head are complete requires a fresh
query. Missing or corrupt state stops the attempt before publication.
Process death with a surviving POSIX volume is the tested boundary.
Whole-volume loss, network filesystems, power loss, automatic failover and
concurrent use of cloned directories remain outside it. Treat the directory
as private query data. Remove it after the recovery window. The tool does
not garbage collect it. If the client disconnects during delivery it may
receive the CSV twice on a retry. Replace the destination on success.

## Earlier remote checkpoint experiment

An empty replacement host might lack the original disk. To measure that
case we explicitly persisted the entire exchange in R2. This costs at least
one additional upload and download per reply. Large durable batch workloads
may justify this cost when redoing work would be worse. The experiment stays
separate from the read-only path.

Creating this kind of job requires both `--r2-checkpoints` and
`--worker-job NEW_FILE`. Reopening a legacy job requires `--r2-checkpoints
--resume-job FILE`. Keep that local handle private. A new owner of an open
job replaces its head conditionally. The old owner can leave orphan objects
but cannot advance the published prefix. Queries, snapshot metadata, tasks,
partial results and checkpoints can remain in `exchange-v1` after success
or failure. There is no automatic deletion. This test uses the private
bucket and never modifies the input index or Parquet files. Do not enable
it for ordinary reads.

### When does remote storage make sense for a read?

A read-only SQL statement can have internal I/O. Keep the table separate
from temporary state and ask which failure is worth paying for.

| Purpose | Example | Decision here |
|---|---|---|
| Merge partial counts | [ClickHouse distributed aggregation](https://clickhouse.com/docs/reference/engines/table-engines/special/distributed) sends partial states to the requesting server. | Reply directly. A coordinator can retry a lost worker. |
| Fit an operation in memory | [DuckDB spilling](https://duckdb.org/2024/07/09/memory-management) moves intermediate state into a temporary directory as needed. | Bound local staging and spill. A spill file alone is insufficient for restart. |
| Recover expensive unfinished stages | [Trino task retries](https://trino.io/docs/current/admin/fault-tolerant-execution.html) can use S3 for intermediate state. Trino recommends that policy for large batch jobs and warns of extra latency for short queries. | Save locally if the volume survives. Consider remote checkpoints only for costly work that must survive losing the volume. |
| Deliver results asynchronously | [Athena results](https://docs.aws.amazon.com/athena/latest/ug/querying.html) go to a managed location or a customer S3 bucket. | Sending a finished result to a client is separate from persisting every worker reply. |

For an example, suppose one query in a thousand loses its coordinator
halfway through ten seconds of work. Even perfect restart saves only
about **5 ms per query** on average. For a two-hour batch with a 1% chance
of interruption halfway through, the equivalent budget is **36 seconds**.
These are illustrative upper bounds before re-planning and replay. A
surviving disk further reduces the value of remote checkpoints. Compare
that expected saving with extra time on *every* query, data retention and
the cost of requests. A strict recovery deadline can change this choice.

## How one answer is made

1. **Freeze the plan inputs.** The [CLI](command.py) binds the exact pin,
   SQL, binary digests, options and nonce. Every occurrence counts, including
   repeated files. The [coordinator](query_job.py) streams the index in
   bounded windows. ZeroLang selects the ranges for each assignment.
2. **Assign bounded work.** A task binds its job, occurrence numbers, masks,
   worker binary and limits. At most twice the reader count is outstanding.
   Reserve the full attempted data read before dispatch, including retries.
3. **Read and reply.** The [worker](agent.py) uses the [packaged handler](../scatter/entry.py).
   Each guest has a read-only root, one CPU, 768 MiB of memory and 320 MiB
   of RAM-backed staging. It has no network, data mount, bucket name or
   Cloudflare credentials. The Mac [relay](fleet.py) checks ordered spans.
   The [binding](read.mjs) checks run, type, range and ETag. The guest
   returns one bounded, task- and attempt-bound result to the coordinator.
4. **Merge privately.** Only a current reply can count. The coordinator
   verifies each decoded length and digest before the final trailer.
   [Optional recovery](journal.py) records completed waves. Check plan
   coverage, native completion, the CSV and any recovery seal before
   releasing the answer. A sealed replay still fetches index pages for
   validation. It needs no worker VM or Parquet read.

Python handles task delivery, I/O, staging, integrity checks and optional
compression. ZeroLang parses, selects, aggregates, merges and ranks.
The CLI bundle omits DuckDB. The comparison harness runs digest-checked
DuckDB 2.0.1 worker and merge SQL over the same assignments. A separate
whole-input answer is the correctness reference.

## Budgets and observability

| Setting | Default for a worker job | Meaning |
|---|---|---|
| `--readers`, `--batch-files` | 2, 2 | 1–4 isolated VMs, 1–8 file occurrences per task. At most eight tasks in a wave. |
| `--attempts` | 3 | 1–4 attempts per task, including interrupted reservations. |
| `--index-window` | 1 | Request up to six independent directory leaves together within one planner frame. Order and budget checks stay on the coordinator. |
| `--groups-in-memory`, `--scratch-mib` | 8,192, 48 | Non-NULL keys and per-process spill allowance. Zero scratch disables spilling. |
| `--stage-mib` | 4,096 | Limit on logical file staging, divided by reader count. Resident range bytes, rounding and spill also have to fit the guest scratch check. |
| `--partial-mib`, `--exchange-mib` | 8, 512 | Decoded bytes per result and total accepted state in MiB. Compression never relaxes either. |
| `--reads`, `--data-mib` | 65,536, 4,096 | Cumulative reserved data spans and MiB for the job. |
| `--index-gets`, `--index-mib` | 16,384, 256 | Index requests and MiB per planning pass. Recovery plans again. |
| `--result-mib` | 64 | Maximum private CSV before publication. |
| `--scan`, `--compress-partials` | Both off | Read all groups for a control. Optionally use zlib level 1 for a smaller partial, otherwise retain the raw body. |

Each result carries a 37-byte header. The [decoder](envelope.py) limits
expansion and rejects trailing bytes. Each task description is capped at
1,000,000 bytes. Worker I/O has a 180 s attempt deadline with separate
limits on R2 calls. The complete query has no hard wall-clock deadline.

The [transport](objects.py) caps each coordinator at 6,144 MiB and
32,768 requests including retries. It reserves the maximum body before
each call and keeps that reservation on failure. These limits reset per
process. For a resumable job, previously reserved attempts and data bytes
remain charged across restarts. The receipt log is capped at 32 MiB, job
and head at 16 KiB each, and each receipt page at 64 KiB.

Attached recovery admits up to 1 GiB of file payloads per job, including
temporary replacements and orphaned files already present on restart.
It checks for 1 GiB of free space beyond each pending write on that
volume. Filesystem metadata and allocation rounding are separate costs.
The Mac also checks a 24 GiB host reserve plus a 4 GiB allowance before
worker startup and each wave. This cannot reserve disk against other
applications. Disposable VMs are removed on shutdown. An abrupt process
exit can leave private scratch or abandoned files. There is no automatic
fallback to remote storage if a limit is reached.

`--stats` sends JSON to stderr. `handoff` identifies the storage policy.
`traffic` and `network` cover object bodies and request counts on this
invocation. A fresh run's multiplier divides R2 body bytes by planned
compressed Parquet bytes. A miss has no multiplier. For a restart include
the failed invocation when estimating total cost. `charged_bytes` is a
conservative admission counter and can exceed actual reads.

`pipe_body_bytes` counts encoded replies on direct and disk runs, including
the header and any repeated completed transmissions. `request_bytes` counts
admitted task descriptions. `local_io` covers the optional log and result
files, excluding ordinary temporary merge, staging and spill files. On
separate hosts include the cost of forwarding tasks and responses even when
R2 traffic stays flat. HTTP headers, TCP retransmissions, framing, local
pipe delivery of the R2 data and the final client CSV are excluded.

## Reproduce the evidence

The following checks work offline with Python and Node.

```bash
python3 -B -S benchmarks/elastic/test_protocol.py
node benchmarks/elastic/test_read_binding.mjs
python3 -B -S benchmarks/elastic/audit.py --check-dashboard
python3 -B -S benchmarks/elastic/test_audit.py
python3 workspace/check.py recovery-model
```

For the routine comparison, use the already prepared
[45-file pin and independent reference](../remote_stream/README.md).
The default runs just six indexed queries. A missing feature, a rare hit
and a filtered top ten each run once on ZeroDuck and DuckDB. At the
recorded sizes that is about 208 MB of R2 bodies in total. This is a smoke
comparison. Use `census` for repeats and local recovery comparisons.
Only the optional `many` and `model` blocks require synthetic or logical
PB fixtures. All active schedules use the index. None repeat the archived
scan controls.

```bash
set -e
df -h .
source benchmarks/elastic/env.sh
mkdir -p .build/elastic
out=$(mktemp -d .build/elastic/reads.XXXXXXXX)
python3 -B -S benchmarks/elastic/reads.py --out "$out"
python3 -B -S benchmarks/elastic/audit.py --check-indexed "$out"
```

Use `--continue-run` to skip finished samples and `--dashboard` only on
the configured private dashboard host. The audit checks schedules, masks,
requests, complete answers and the saved recovery evidence. A changed
input, missing timing or transport retry requires review.

For a larger block choose one of `census`, `many` or `model` before `--out`.
Use a fresh directory per block and pass the same name with `--block`
to the audit. For a process failure drill, `bash benchmarks/elastic/cli-test.sh`
and `python3 -B -S benchmarks/elastic/disk_recovery.py --out "$out/recovery.json"`
use the small prepared `.build/elastic/samples/first` fixture. The drill
stops its own test processes and damages only temporary local checkpoints.

**Separate write experiments.** [Fixture creation](prepare.py) publishes
synthetic data and requires a fresh run. The archived [R2 exchange study](campaign.py),
[conditional race](race.py) and [legacy restart drill](recovery.py) write
retained objects. They are unnecessary for the GET-only comparison. Their
earlier results and failure receipts remain in [measurements.json](../results/elastic/measurements.json).
