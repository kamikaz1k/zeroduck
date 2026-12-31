# Adding and retiring readers during a query

A reader has two jobs. It downloads the selected Parquet ranges, then
holds a small part of the answer until the merger has checked it. A
reader that has stopped downloading can still be essential to the query.

[Measured runs](../results/platforms/capacity.md) · [Pool setup](README.md)
· [Rolling merges](../../engine/sql/exchange/README.md#running-past-1024-tasks)

## Who controls what

* A trusted deployment assigns four stable TLS addresses to a **dedicated,
  single-query** pool. One running process occupies each active address.
  The operator chooses when to start a process or withdraw a reader. A
  Kubernetes operator could do this. No cluster API is required in ZeroDuck.
* ZeroDuck binds SQL to the pinned snapshot, assigns work to admitted
  readers and tells the operator when a process is safe to stop. The native
  SQL, projection and merge programs are unchanged. The Python pool
  coordinator handles dispatch and message validation for both engines.
* The first `--reducers` slots own the sorted counts for the duration of
  the query. They must start together. One reducer permits one to four
  readers. Two reducers let two additional processes come and go. A
  withdrawn owner stops reading but must stay alive to finish its merge.
  With four owners there is no process to release early.

Keep the listener port and the peer-to-peer data port reachable during
drain. A load balancer that routes a slot to arbitrary replicas is unsafe.
A plain scale-down that immediately sends SIGTERM can destroy counts.
Use an operator that waits for the release acknowledgement. This preview
does not install a controller, manage cloud resources or migrate reducers.

## Run a dedicated job

Build and configure the [native worker pool](README.md). Enable
`dedicated_peers` and use four distinct worker endpoints. Obtain the
current slot and process identity from each worker's authenticated
`GET /ready` over its TLS connection with the configured bearer token.
An unauthenticated probe only reports health. Use a private directory
on the coordinator, preferably tmpfs. The controller atomically replaces
`ready.json` using a temporary file in the same directory. The worker
IDs below are illustrative.

```json
{"revision":1,"workers":{"0":"7a234ff8d000c02a"}}
```

```sh
./zeroduck --worker-pool "$pool" --native-dir "$native" --pin "$pin" \
  --distributed-sql --reducers 1 --stage-tasks 256 --peer-timeout-s 600 \
  --peer-membership "$run/ready.json" --peer-status "$run/status.json" \
  --peer-link-mib-s 64 --auto-batch --stats \
  -q 'SELECT COUNT(DISTINCT cell_id) FROM t WHERE feature_id=7'
```

Only the controller writes the ready list. Only the coordinator writes
status. Use separate paths for each query. Both files are local control
messages. Neither is a durable query log. Without these flags there is
no status-file traffic. Readers never get object-store write credentials
from this protocol.

### Start a reader

First start a process and verify its readiness. Add its identity to a
**complete** list and increase the positive integer revision. A smaller
revision, a conflicting list at the same revision, duplicate identities
or an unknown slot fail the query. The ready list is limited to 4 KiB.
Slot keys are the strings `"0"` through `"3"`. Keep at least one reader.
The other slots can be absent.

```json
{"revision":2,"workers":{"0":"7a234ff8d000c02a","1":"c2091a47478800ce"}}
```

The coordinator admits the process at a wave boundary. The new reader
checks the query identity and joins the current round empty. It cannot
serve an earlier prefix. Map, merge and peer requests check the expected
process ID. Each result must also match its query, partition, task and
attempt. A new process on the same address cannot supply an old result.

### Read demand

Status reports the current query scope and revision, ready slots,
outstanding reads, held results, draining slots and pinned owners.
`runnable` counts the currently visible unassigned tasks in a lookahead
of at most four. `oldest_ns` is their queue age. `max_runnable` and
`max_wait_ns` preserve peaks between samples. This is a lower bound on
remaining work in a streaming plan. The coordinator publishes membership
changes and the final release immediately, with unchanged samples limited
to four per second at scheduling boundaries.

`--peer-link-mib-s` applies a **single data-read allowance per query**.
The next wave waits out the previous wave's projected transfer time.
Adding workers, switching input tables or retrying a task does not grant
a new allowance. The initial wave can burst. A value of 64 means an
8 MiB wave reserves 125 ms. `link_permille` reports cumulative completed
Parquet payload against the configured rate. It can temporarily exceed
1,000. It excludes index traffic, control messages, TLS and peer transfers.
It is null when the rate is unspecified. A separate network limit is
needed for a strict cap across independent queries.

### Retire a reader

Withdraw the process from the next complete revision while keeping it
reachable. The coordinator checks the list at bounded scheduling points.
Already dispatched calls may complete. Withheld counts force a merge
before more tasks are issued. Each owner must acknowledge complete,
non-overlapping coverage before sources can discard those counts.

```json
{"revision":3,"workers":{"0":"7a234ff8d000c02a"}}
```

Wait until the same query's status has observed the new revision and
`released["1"]` exactly matches `c2091a47478800ce`. Then stop that
process. The final `closed` phase means the peers have released the
query. Use the CLI exit status and result for query success. Do not infer
success from the release message. A replacement uses a fresh process ID
and a newer revision. Never cancel a retirement by silently substituting
a process or reuse a receipt from a previous query.

## Optional recovery for long reads

For a single input using one or two reducers, add `--retry-reader`,
`--attempts 3` and `--peer-disk-mib 192` to the command above. Configure
[private temporary disk](../../engine/sql/exchange/README.md#using-a-private-disk-for-a-large-number-of-keys)
on the coordinator and each worker. A reader can only be declared lost
by the trusted controller. For example, if process 1 from revision 2
has died, the replacement for revision 2 can be

```json
{"revision":3,"workers":{"0":"7a234ff8d000c02a"},"lost":{"1":"c2091a47478800ce"}}
```

This narrow path handles one confirmed **non-owner** loss observed at a
quiet boundary between waves or just before sealing the map stage.
The state already merged into owners stays intact. The coordinator
retains only current-stage descriptors for replaceable sources, up to
8 MiB of serialized payload and at most one record per active task.
It folds early if the next wave would exceed that limit. That can cause
extra merge work and temporary disk writes on large descriptors. Replacement
tasks use the original version, task ID, byte ranges and a new attempt.
The original receipt and each partition digest must match. The new
address replaces the old one in the existing manifest position. The
logical task count cannot advance twice. Retry attempts, bytes and
GETs consume the original budgets.

A failure in an active call, an ambiguous timeout, a second loss, a
missing owner, a lost coordinator or an exhausted budget can still
abort a query. No automatic full restart is performed here. The separate
`--peer-replay` mode can restart a **fixed** fleet once. Short reads
can simply be resubmitted by the caller if needed.

## What gets written

| Location | During an ordinary read | With the optional recovery settings |
|---|---|---|
| Object storage | Only index and Parquet GETs | Same, plus any replacement GETs |
| Coordinator RAM | Plan window and receipts | Up to 8 MiB of extra serialized task descriptions |
| Local control directory | Atomic status updates if configured | Same |
| Temporary Linux disk | Local scratch and result files when disk mode is on | Same reducer runs and scratch, no new recovery journal |

The [bounded TLA+ model](../../verification/scatter/README.md#reader-retirement)
tests when it is safe to release a reader. The [offline protocol tests](test_membership.py) cover stale revisions
and replies, lost owners, failed releases, conflicting replacements,
rate and retry budgets, and projection order. The physical tests run
isolated processes on one host. Neither these tests nor the previous
local instruction proofs establish correctness of a production Kubernetes
controller or every possible process failure.
