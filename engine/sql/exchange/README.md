# Dedicated peer exchange

[Staged queries](../../../benchmarks/results/platforms/rounds.md) · [Measured crossover](../../../benchmarks/results/platforms/reducers.md) · [Protocol checks](../../../benchmarks/platforms/test_exchange.py) · [Native tests](../../../benchmarks/scatter/test_route.py)

Use one merger for small reads. For a large grouped count on the study
schema, four dedicated Linux ARM64 workers can also merge the keys.
Build with `bash engine/sql/exchange/build.sh` after the usual planner and
scatter builds. The coordinator needs the native directory. For example,
given an installed four-slot pool and a pinned ZDR1 index, run

```sh
./zeroduck --worker-pool pool.json --native-dir .build/vm-input/remote \
  --pin snapshot.json --readers 4 --reducers 4 --stats \
  -q 'SELECT cell_id,COUNT(*) n FROM t WHERE feature_id=1805 GROUP BY 1 ORDER BY 2 DESC,1 LIMIT 10'
```

Omit the final LIMIT for complete output. The canonical order and aliases
shown here are required for the peer preview. The native planner first
binds the SQL. The transport then restricts enabled statements to this
shared grammar. A different feature key and positive limit are allowed.

## Deployment boundary

Use the [ordinary pool configuration](../../../benchmarks/platforms/README.md#deployment-boundary)
with `"dedicated_peers": true`, four distinct HTTPS endpoints in fixed slot
order and a private CA. Add `--exchange` when building both Docker contexts
with `bundle.py`. Start each worker with the Python entry point
`/var/task/peer_worker.py /config/worker.json`. The worker file has
`slot` (0 to 3), `peers` (four single-label DNS names in that same order),
the existing read-only `origin`, plus relative `cert_file`, `key_file`,
`ca_file` and `token_file` paths. Certificates cover the peer names.
Use a private network. The same deployment token authenticates all five
processes. Only the coordinator holds permission to sign range grants.
TCP 8080 accepts serial work and 8081 serves immutable pieces during
reduction. Jobs cannot select peer URLs. The experiment assumes trusted
workers and one query at a time. It excludes automatic scheduling, durable
checkpoints, concurrent tenants and Lambda invocation endpoints.

## Protocol

1. The driver pins the query, snapshot, binary and owner count for a
   fresh session. Readers run the ordinary partial SQL. The native router
   sends the same signed INT32 key to the same owner on both wire formats.
   NULL belongs to owner zero. Workers retain compressed partitions locally.
2. The driver verifies exactly one description per task and owner, including
   empty partitions. A piece address binds the session, assignment,
   source slot, attempt, input digest, destination and raw and encoded
   checksums. It sends the accepted list to each owner.
3. Owners pull only their pieces over authenticated HTTPS. Pieces already
   on the slot stay local. An owner feeds the native merger only after
   validating lengths and hashes. The owner applies its limit after the
   last contribution. An owner reply is bound to the entire request and
   attempt. A lost reply can be retried on another slot.
4. The coordinator checks all owner results. The native k-way merger
   compares counts descending, then keys ascending with NULL last. A key
   below rank K locally has K better keys globally, so K candidates per
   owner suffice. Every owner must finish even if a query requests one
   row. No CSV is published before successful completion. Release on exit
   and a five-minute idle expiry bound retention. No query writes to
   object storage.

### Running past 1,024 tasks

Set `--stage-tasks` between 1 and 1,024. It defaults to 256. A task
may cover several files. The first batch stays on the ordinary path
if the query ends there. When another wave would exceed the window or
a worker's byte budget, the following steps free space.

1. Each owner merges counts for the new tasks into a sorted run.
   For example, after seven full batches it can have runs covering
   batches 1–4, 5–6 and 7. Batch 8 causes one merge of all four
   contributions. Smaller jobs avoid repeatedly rewriting early counts.
   Unequal batches use the bit length of each run's task count to decide
   when to merge. When described input grows beyond 12 MiB the owner
   combines all its runs to collapse duplicates.
2. On each input the runs must cover consecutive task numbers starting
   at 1. An owner may keep at most one run for each bit length. An empty
   partition still needs a receipt. A missing or changed interval, side,
   request digest or receipt rejects the advance. The workers return
   receipts, keeping the counts on their own slots.
3. Only after **every** owner has a verified result can workers discard
   maps and superseded runs. Both preparing the same merge and confirming
   the same advance can be retried. A late retry cannot free a newer batch.
4. The final merge reads the remaining runs and any last tasks. A key's
   count is complete only then. Multiplying counts, dropping duplicates
   or taking a top ten earlier can change the answer.

`--peer-timeout-s` sets the job budget from 1 to 86,400 seconds (default
180). Individual operations and grants stay short. The following
settings reproduce the large query's limits with an existing pool and
an equivalent pinned inventory.

```sh
./zeroduck --worker-pool pool.json --native-dir .build/vm-input/remote \
  --pin snapshot.json --reducers 4 --distributed-sql --stats \
  --batch-files 4 --stage-tasks 256 --peer-timeout-s 7200 \
  --reads 1000000 --data-mib 1024 --index-gets 100000 --index-mib 256 \
  --index-window 4 --attempts 3 --groups-in-memory 8192 \
  -q 'SELECT COUNT(DISTINCT cell_id) FROM t WHERE feature_id=7'
```

| Budget | Dedicated CLI default | Large test |
|---|---:|---:|
| Active task records | 256 | 256 |
| Parquet GETs | 65,536 | 1,000,000 |
| Parquet payload | 8,192 MiB | 1,024 MiB |
| Index GETs | 16,384 | 100,000 |
| Index payload | 256 MiB | 256 MiB |
| Time | 180 s | 7,200 s |

A Parquet GET can contain several selected groups. Multiple GETs can
share a connection inside one task. Each GET still counts and requires
its own grant, matching version and checked bytes. Check the expected
object and exchange volume before choosing your budgets.

A missing generation on a reachable worker fails the query by default.
Use `--peer-replay` with at least two attempts to allow a single new
session from the original pins. The driver charges earlier reads,
attempts, partials and transfers and keeps the original deadline.
Corrupt data, a time limit or a different snapshot cannot trigger a
replay. The dedicated peer mode requires the coordinator and all four
endpoints to be available. It has no attached-disk restart or permanent
node replacement.

Each partial is limited to 8 MiB and each reader retains up to 32 MiB
of compressed map pieces. By default each owner has a separate 24 MiB raw limit for
runs across both sides and up to 24 MiB per decoded reply, subject to
an equal division of remaining capacity. Final input and output have
separate 64 MiB spools. The peer payload and owner wire reservation
is at most 512 MiB including retries. Control messages are separately
bounded and counted. Hard Linux memory and scratch caps can bind first.
More tasks can still exhaust a byte budget or the signed 64-bit ordinal.
See the [memory layout](../../MEMORY.md#dedicated-worker-pool),
[protocol tests](../../../benchmarks/platforms/test_rounds.py) and
[bounded protocol model](../../../verification/scatter/README.md#staged-merges).

## Using a private disk for a large number of keys

The [S18 disk study](../../../benchmarks/results/platforms/spill.md) exercises the
same SQL subset on a dedicated pool. The option applies to
`--distributed-sql` only. Keep the default path for small reads. On **each**
of the four workers and the coordinator, provide a separate local disk,
a private directory owned by the service user (mode 0700) and set the
following variables before starting the process.

```sh
export ZERODUCK_PEER_DIR=/retained
export ZERODUCK_PEER_MIB=3072
```

The coordinator must have the updated binaries in its native directory.
Rebuild both exchange bundles when upgrading. Here is a one-table example.

```sh
./zeroduck --worker-pool pool.json --native-dir .build/vm-input/remote \
  --pin snapshot.json --reducers 2 --distributed-sql --stats \
  --peer-disk-mib 3072 --result-mib 256 \
  -q 'SELECT DISTINCT cell_id FROM t WHERE feature_id=7 ORDER BY 1'
```

* Request 192–3,072 MiB **per process**, at most the deployment allowance.
  Admission checks for that much free space plus 64 MiB. Use a dedicated
  filesystem or quota for isolation. A free-space check reserves no blocks.
  At the upper setting allow for five users of 3 GiB each if they share a
  device. A memory-backed directory can exhaust the memory limit.
* One share is the requested MiB divided by six and rounded down.
  The cap on an owner's retained generation across both inputs is one
  share minus 256 KiB, up to 511.75 MiB. Input staging and decoded
  output have separate limits of the same size. All owners together
  share the final input cap. Reservations for retries, uneven partitions
  and the 512 MiB exchange limit can bind sooner. The default client
  result limit remains 64 MiB. Raise it up to half the disk request,
  capped at 512 MiB.
* **Temporary local writes** hold partial counts, intermediate joins,
  attempt replies and the verified final answer. Workers retain the old
  generation until the coordinator accepts its replacement. The sorted
  merge reads one cursor per input and checks even the rows past a limit.
  A one-table count or sort goes straight from that merge into a private
  reply. The coordinator checks lengths and hashes before accepting it,
  then merges and verifies the answer before copying it to the client.
* **Object-store writes and crash-recovery writes are both zero.** The
  private files cover the current query only. Retried disk work goes to
  the same worker. An expired or lost generation fails the query unless
  the caller enabled a bounded replay. Process restart cannot use these
  files to resume a query. An I/O error or a full disk fails the query.

The [disk layout](../../MEMORY.md#dedicated-worker-pool),
[tests](../../../benchmarks/platforms/test_spill.py) and
[local arithmetic proofs](../../../verification/disk_merge.py) describe
the limits. The proofs cover ten small instruction sequences under
explicit input bounds. They leave the heap ordering, external storage,
protocol and whole-query correctness open.

## Executable

[route.hex](route.hex) uses a 64-byte little-endian header containing
mode, fan, limit, reserved zero and four stream sizes. A regular input
file is bounded to 64 MiB including the header. In modes 1 and 2 the
limit and stream sizes must be zero. One length-prefixed body per owner
follows on stdout. Mode 1 takes a [ZeroDuck binary count](../scatter/README.md).
Mode 2 takes headerless integer/count CSV. Mode 3 takes the concatenated
sorted owner streams and writes the global order through a 64 KiB buffer.
It verifies the order and ownership of each supplied row even past LIMIT.
It relies on the native aggregate for key uniqueness.

[Four ZeroLang contracts](../../../verification/exchange.py) bind to
the packed image. Both Z3 and Bitwuzla checked the owner computation,
two bucket offsets and the cursor address. The negative control wrongly
maps every key to zero. [Receipts](../../../benchmarks/results/scatter/exchange-proofs.json)
cover those slices with their preconditions. Parsing, comparison,
transport, coverage, program composition and whole-reader safety remain
outside the proof.

## Distributed SQL on pinned tables

Add `--distributed-sql` with `--reducers 2` or `--reducers 4` to opt in.
The [measured queries](../../../benchmarks/results/platforms/relations.md)
use the four dedicated workers above. Run the first query like this on
the Linux ARM64 coordinator.

```sh
./zeroduck --worker-pool pool.json --native-dir .build/vm-input/remote \
  --pin snapshot.json --reducers 4 --distributed-sql --stats \
  -q 'SELECT COUNT(DISTINCT cell_id) FROM t WHERE feature_id=2085'
```

The statements below show the other supported forms. Run one at a time.
Keep the aliases and position numbers shown. Each side can independently
choose `cell_id` or `value_count` as its signed INT32 key. The selected
key of a join must be its left key. The predicate stays on `feature_id`
and takes a signed INT32 literal. Ordered results accept a positive INT32
limit. Grouped ranking accepts limits up to 131,072. Scalar queries take
no limit. Key order is ascending with NULL last.
The binder accepts a single statement, including mixed case, whitespace
and an optional trailing semicolon. Other shapes fail before data reads.

```sql
SELECT DISTINCT cell_id FROM t WHERE feature_id=2085 ORDER BY 1
SELECT cell_id FROM t WHERE feature_id=-7 ORDER BY 1 LIMIT 20
SELECT COUNT(*) FROM t a JOIN t b ON a.cell_id=b.cell_id
  WHERE a.feature_id=-7 AND b.feature_id=9
SELECT a.cell_id,COUNT(*) n FROM t a JOIN t b ON a.cell_id=b.cell_id
  WHERE a.feature_id=-7 AND b.feature_id=9 GROUP BY 1 ORDER BY 1 LIMIT 20
SELECT a.cell_id FROM t a JOIN t b ON a.cell_id=b.value_count
  WHERE a.feature_id=7 AND b.feature_id=7 ORDER BY 1 LIMIT 50
SELECT DISTINCT a.value_count FROM t a JOIN t b ON a.value_count=b.cell_id
  WHERE a.feature_id=9 AND b.feature_id=7 ORDER BY 1
SELECT COUNT(DISTINCT a.cell_id) FROM t a JOIN t b ON a.cell_id=b.cell_id
  WHERE a.feature_id=7 AND b.feature_id=9
SELECT a.cell_id,COUNT(*) n FROM t a JOIN t b ON a.cell_id=b.cell_id
  WHERE a.feature_id=7 AND b.feature_id=9 GROUP BY 1 ORDER BY 2 DESC,1 LIMIT 10
```

For a join with a **second table or snapshot**, use `JOIN u b` in any
join and supply `--right-pin`. The two tables must use the same three
INT32 columns and be reachable through the configured object-store
origin. Each version stays fixed for this query. Selecting two pins
does not create a catalog-wide transaction.

```sh
./zeroduck --worker-pool pool.json --native-dir .build/vm-input/remote \
  --pin left.json --right-pin right.json --reducers 4 --distributed-sql --stats \
  -q 'SELECT COUNT(*) FROM t a JOIN u b ON a.cell_id=b.cell_id WHERE a.feature_id=-7 AND b.feature_id=2085'
```

`JOIN t b` reads the left pin twice logically. `JOIN u b` always uses
the second input, even if both predicates look identical. Supplying a
second pin to a one-table query or omitting it for `u` is an error.
For key `k`, every left occurrence matches every right occurrence, so
there are `left[k] × right[k]` pairs. NULL keys never match. The ordered
key projection repeats the key once per pair. DISTINCT queries only
need the presence of both keys and avoid computing the product.
For a self-join on the same filter **and** column, one read supplies
both sides. Different columns, filters or table names use independent
plans and can fetch overlapping Parquet ranges twice. Projecting fields
outside the join key would require retaining more than counts.

### What runs where

* The 4,656-byte `relations` ELF binds the statement to an operator, key
  columns, one or two signed filter literals and a limit. The coordinator lowers the bound
  filters to ordinary grouped counts and verifies them with the existing
  planner. The Python code handles plans, TLS, limits and receipts.
* Each physical input has its own job digest. Receipts bind the side and
  accepted attempt. No partial answer is exposed between input passes.
  For unequal filters, each pass gets half of each read budget, with
  any odd unit assigned to the first. Both inputs share one active task
  window. Either side can be empty.
* A reducer pulls its partitions and merges equal keys with the
  `ordered` variant of the spillable gatherer. It preserves a separate
  NULL count. The [overlay](../scatter/ordered.patch) adds 80 bytes.
  By default an owner stages at most 24 MiB across its sides, in
  addition to its spill limit. Intermediate arithmetic uses checked
  unsigned 64-bit counts. Exceeding a cap or overflowing rejects the job.
* The native operator uses two ordered cursors for a join, or the number
  of non-NULL keys for a distinct count. Each scalar owner emits one
  subtotal including zero. For an ordered answer the coordinator merges
  owner streams. Only the projection that preserves duplicates expands
  counts back into rows. For a limit of K, no key beyond a worker’s
  first K distinct keys can enter the first K globally. Expansion and
  final truncation happen after merging. The final answer remains in a
  checked local spool until all workers and the final process succeed.

[relations.hex](relations.hex) extends the shared router with
[a checked overlay](relations.patch). Mode 3 merges ordered keys,
using style 0 for grouped counts, 1 for distinct keys and 2 for expanded
rows. Modes 4, 5, 6 and 7 count distinct keys, count pairs, emit grouped
pairs and emit ordered counts respectively. Mode 8 sums scalar
streams. Mode 9 binds SQL. Modes 10 and 11 run the two join operations
on a single validated input using a second cursor. For grouped joins,
style 1 emits one per matching key. Style 2 emits binary products for
the spillable ranker. Its final merge uses the native count router.
The build checks
the code, branch targets, grammar data and NX stack in the packed images.

[Protocol tests](../../../benchmarks/platforms/test_exchange.py) and
[native differential tests](../../../benchmarks/scatter/test_relations.py)
exercise missing and damaged streams, side mixups, failed tasks, NULLs,
skew, limits, overflow and forced spill. The
[packaged smoke test](../../../benchmarks/platforms/peer_smoke.py)
runs the public driver and peer entry points without a DuckDB executable.

The [ten additional instruction checks](../../../verification/relations.py)
cover the low word of multiplication, the high word for two unsigned
32-bit operands, two accumulator additions, the pair of cursors for
identical inputs, the high word of a decimal multiply by ten, the two
column flags and two buffer calculations for ranked products. The
[physical gate](../../../benchmarks/scatter/test_staged.py) compares
all 54 operator and key combinations with direct DuckDB answers on
dictionary and plain Parquet using one task per batch.
Z3 and Bitwuzla both rejected the deliberately incorrect sum-of-counts
formula. See the [receipts](../../../benchmarks/results/scatter/relations-proofs.json).
The local proofs do not establish the correctness of arbitrary products,
the entire overflow path, the SQL grammar, the network or the final answer.

A separate [TLA+ exchange model](../../../verification/scatter/README.md#two-input-exchange)
checks two pinned inputs, three map tasks and two reducers. TLC reached
10,576 states and detected nine intentionally broken rules. This model
exercises missing empty partitions, old attempts, input identity, lost
replies and premature output. It assumes the framing checks succeed.

