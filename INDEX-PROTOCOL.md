# How an index becomes safe to read

This is the experiment's protocol for a fixed, unpartitioned Iceberg v2 table
on private R2. See the [five goals and targets](CENSUS-PLAN.md#next-goals).
The table is authoritative. The index can lag. A query always has one pinned
table snapshot.

The newer [streaming reader](engine/sql/remote/README.md) implements
the **exact root** case below. A trusted receipt pins the result of a
separate coverage audit. It uses the same candidate invariant and reads
mandatory groups even if the indexed key is absent. It never follows a
moving head or reconstructs an ancestor chain. The staged updates and
lag handling on this page describe the earlier Iceberg adapter.

## The invariant

For a predicate key and every live file in the pinned snapshot, **every row
group that contains a match must be in the selection**. An extra candidate
costs time. A missing candidate changes an answer. ZeroDuck or DuckDB still
checks the original predicate on the selected data. A verified empty selection
for this aggregate yields count 0 and sum NULL. Grouped queries emit
zero rows for a verified miss.

| State | What the reader can use | What it must do |
| --- | --- | --- |
| Exact root available | Validated directory and posting pages for this snapshot | Select all positive slots and all explicit scan groups |
| New snapshot, older root | A verified ancestor and the changes from the intervening manifests | Remove retired files, keep hits in unchanged files, include **every** group of each added file |
| No usable ancestor | Committed file inventory | Scan all groups within budget or return an explicit error |
| Invalid object, unsupported delete, unknown lineage or exhausted budget | No negative inference | Refuse this plan. Never convert a failure to an empty answer |
| Reader already pinned | Old immutable root and retained data for that version | Keep using that version until release, even after a new root becomes visible |

Example. A and B were indexed. A compaction retires B and adds C. While C
is being indexed, the query can reuse hits from A and must scan C. It must
ignore B. Only a reader still pinned to the original snapshot can return
rows from B.

## Commit and publication

1. The producer closes a file and uses its content digest in its immutable
   name. The test catalog commits Iceberg metadata by a conditional update of
   a single pointer. A committed snapshot and its manifest list identify the
   winning files. A notification contains a table UUID, snapshot ID and
   sequence number. It never supplies the delta.
2. The writer validates the table and schema. It reads the direct lineage
   from its last verified checkpoint. It reconciles additions and retirements
   using the Avro manifests, checks descriptor identities and table totals,
   and refuses a gap it cannot resolve. A cold start uses the full inventory.
   An event on another branch cannot advance the checkpoint.
3. For each changed file the writer verifies the footer, physical field IDs
   or the pinned legacy mapping, object identity and group boundaries.
   ZeroLang turns eligible Snappy INT32 dictionaries into sorted distinct
   keys. It folds keys into a bitmap of up to 256 group slots. A file may
   span blocks. A slot is scoped to its immutable block, never a row address
   that survives compaction. Directories map live slots to file and group.
4. Write immutable data pages and directories first. Bind the root to the
   table UUID, snapshot ID, sequence, field, partition count, manifest-list
   **location** digest and aggregate inventory. Publish at a create-only key
   for that snapshot. On conflict, only byte-identical content is an
   idempotent success. Reopen and validate the root before advancing the
   in-memory checkpoint. The Iceberg commit and the index publication are
   separate visibility points.
5. An abandoned upload has no readable root. A lost acknowledgement can
   leave a complete, readable root. Restart from the nearest verified
   ancestor including the current snapshot. The pilot bounds this search
   to 32 snapshots. Duplicate events do no writes. Superseded versions
   may remain uncovered. Old readers keep separate immutable handles.

### What the writer knows after a missing reply

A successful conditional update is the table commit. Receiving the response
is a different event. Repeating the same request with the old ETag after
a successful update can produce a conflict. Reporting that as a definite
loss could invite a second append of the same rows.

[The transport](benchmarks/census/ice_store.py) makes one attempt to
update the catalog pointer. [The catalog](benchmarks/census/ice_catalog.py)
treats the following outcomes differently.

| Evidence | Safe conclusion | Consequence |
| --- | --- | --- |
| Valid acknowledgement | Committed | Continue with the exact version |
| Direct precondition failure on the only attempt | Rejected | Refresh the parent before proposing work again |
| Lost or invalid reply, fresh pointer at the proposed metadata location | Committed | Continue after confirming the pointer |
| Lost reply, old location | Unknown | The first request may still be in flight |
| Lost reply, another location | Unknown | An intervening writer may have built on the update |
| Lost reply, failed reread | Unknown | Stop and recover from authoritative history |

Metadata locations are unique, immutable and never reused in this study.
The diagnostic read is an ordinary bounded read and can itself retry.
An uncertain outcome clears the commit timer and raises
`CommitStateUnknownException`. It supplies no authorization to replay data
or publish an index. Reconcile committed snapshots before another attempt.
A caller's request IDs, automatic deduplication of business events and a
general transaction recovery service are outside this prototype.

[Both solvers](verification/README.md#a-lost-catalog-reply) checked the
ordering model. [34 simulated cases](benchmarks/census/test_catalog_ack.py)
exercise table creation and update through the real retry code.
The model assumes reliable conditional writes and distinct object names.
The [local and R2 histories](benchmarks/results/census/PROTOCOL.md#when-a-writer-cannot-tell-if-it-committed)
include two indistinguishable readbacks where one includes the client's
rows and the other excludes them. In each case we checked the full file
set, four intervening changes and 14 SQL comparisons across five pins.

### Before trusting a fast path

An already published directory can answer without opening a manifest.
[Admission tests](benchmarks/census/test_publication.py) deliberately
present a valid root with inconsistent metadata. Reject a snapshot that
identifies a different schema, or advertises deletes or a malformed delete
count. Keep rejecting delete-file manifests on the construction and cold
inventory paths. An absent summary field offers no proof of coverage.
This still depends on immutable catalog metadata and correct construction.

JSON can distinguish an integer from a boolean and a decimal, even when a
host language treats them as equal. Compare canonical bytes for the root
identity and the proposed draft binding. Require integer partition counts,
limits, bounds and routing slots. These checks use local data.

An object read is bound to its expected version and requested range. A valid
whole file returned for a smaller range would be misplaced at that range's
offset. Refuse it, a truncated body, the wrong object, changed byte numbers
or a mismatched write acknowledgement. The [transport tests](benchmarks/census/test_transport.py)
exercise these cases with injected responses. They also check that an
incomplete local projection write fails before SQL. The experiment still
refuses to start with Python assertions disabled because its independent
test oracles use them. The adapter performs I/O and validates the replies
outside assertions.

### What the checks establish

- Check every new ordered key list against a second Snappy decoder and an
  independent unique operation over the same dictionary bytes. For every
  new block check that each distinct input pair has its exact output bit.
  Require strict ordering, nonempty records and equality between the
  number of input pairs and the population of **all** output bits, including
  padding. Inclusion plus equal cardinality rules out extra pairs. This
  applies to upper routes and leaves. These writer checks require no extra
  Parquet requests. They add CPU cost.
- A dictionary may legally contain unused entries. Publication can guarantee
  dictionary coverage without reading all the data pages. An independent
  [full decode audit](benchmarks/results/census/creation-audit.json) read
  1,781,883,877 rows of the retained 107-file Census slice. It compared
  76,180,216 bits across 3,416 groups and 22,301 keys against actual rows.
  There were 50,145,208 positive pairs and zero differences.
- [13 local ZeroLang contracts](verification/README.md#secondary-index-creation)
  cover selected instruction sequences, including setting the correct
  membership bit. Publication, consistency and recovery are tested. They
  have no end-to-end formal proof.
- [Creation tests](benchmarks/census/test_creation.py) include signed
  extremes, NULLs, duplicate keys, 30-group transport boundaries, 31/32/33
  and 255/256 slots, 2,049 keys, bad key lists, swapped or extra postings,
  padding, stale responses, overlapping work and a failed publication.
  A separate [live test](benchmarks/census/live_commits.py) uses real
  Iceberg commits and compares to independently decoded rows and full SQL
  scans.

### Four failures identified during review

| Finding | Change | How to read the result |
| --- | --- | --- |
| The ninth append opened all 32 partitions | Refresh summaries from existing verified index pages before reaching the eight-generation cap. Recover a legacy range-only directory from its leaves when possible. | After 12 all-partition appends the rare key opened one partition and an absent key opened none. This also held for 512 populated partitions. |
| Small postings accumulated | Refold a bounded suffix of small blocks with the new lists. Reuse the surviving slots only. No extra Parquet reads. | The eighth lookup fell from 17 to 5 cold index requests locally. The observed cycle was 3, 5, 7. A writer now reads some old index bytes. |
| One miss stalled unrelated warm queries | Release cache locks before network I/O. Recheck admission under lock. No slot number can outlive its lock. | With two simulated 300 ms transfers the warm lookup went from 609.4 ms to 0.84 ms in one run. A barrier test requires it to finish while the cold GET is paused. Concurrent misses may pay for the same page twice. |
| A partially dictionary-encoded group prevented publication | Record explicit scan ranges for plain, mixed, all-null or unproven groups. Keep routing conservative. The older resident layout switches to paged storage for these inputs. | Six keys agreed with independent counts and sums for both engines, with and without indexing. One hit exists only in a plain data page. Unrecognized layouts still fail closed. |

[Original reproduction](benchmarks/results/census/creation-before.json) ·
[New writer](benchmarks/results/census/creation-after.json) ·
[512-partition run](benchmarks/results/census/creation-512.json).
These tests used actual guest builds and probes with a local metered store.
A cold lookup excludes the already opened snapshot root. The 512-partition
test has 6,144 files, and says nothing about measured petabyte throughput.

## What happened on private R2

The [live pilot](benchmarks/results/census/live-pilot.json) used four actual
Iceberg snapshots, three distinct Linux VM kernels, independent host
processes, one Mac and a shared local Wrangler transport. The producer
wrote four 32,768-row Census samples and replaced two with one file that
crossed an old group boundary. The writer got no output list. Each
injected publication exception was followed by a real writer process exit
and restart. Physical machine failures and storage outages were out of scope.

- Initial absence, an append with no notification, an interrupted
  publication and a later recovery all returned the expected counts and
  sums. Recovery walked two commits. A stale event and duplicates caused
  zero new writes. The three rejected conditional object writes during
  recovery matched existing immutable content on HEAD.
- Both readers checked current and pinned snapshots. The test includes an
  earlier snapshot while a publication was in flight, a lost acknowledgement
  after root publication, a publisher restart, and one cold reader restart
  while the publisher was offline. Both warm repeats had zero index GETs.
- All 24 reader checks passed. Each reader executed 22 full-scan engine
  calls and 20 selected calls. Total 84 SQL executions. A verified miss
  short-circuited two engines per reader. One warm check measured lookup
  only. The two engines consumed shared projected data within each case.
- Across both readers the pilot issued 435 GETs and 88 HEADs and received
  21,477,147 bytes, including the full scans. The producer and publisher
  together used 111 GETs, 15 HEADs and 38 PUT attempts. The numbers are
  client requests and payloads, not a storage invoice.

### Intentional bounds

- A partition with explicit scan groups must be reachable for **every**
  key. If a summary exceeds 131,072 distinct keys, the writer can use
  conservative key bounds. Full, already routed or large leaf blocks stay
  immutable. The tail merge accepts fewer than 256 slots, at most 1 MiB
  decoded postings and at most 4,194,304 potential pairs. This bounds the
  extra work per partition. It does not guarantee constant read cost for
  unlimited growth or a large vocabulary. Old route hits can overselect.
- A budget rejection is visible. The normal limits include 512 index
  requests, 32 MiB of index payload, 65,536 selected file descriptors and
  1,048,576 groups. Query data, footer, decompression and cache budgets
  are separate. See [the limits](benchmarks/census/ice_limits.py).
- Each ancestry check, including an out-of-order publisher notice, stops
  after 4,096 parent links. At each hop compare the parent plus additions
  minus retirements with the child's file, row and byte totals. This uses
  already admitted metadata. Two missing changes could otherwise cancel.
  Equal totals cannot identify a swap between two same-sized files.
  File identities, direct ancestry and the catalog trust assumption still
  matter. [Boundary tests](benchmarks/census/test_protocol.py) cover
  three links under a three-link and a two-link limit, an omitted change
  and its inverse, and corruption of each intermediate total.
- The single-threaded benchmark subscriber retains at most 32 open indexed
  views, plus one speculative catalog handle. These are count limits. Heap
  use depends on the table metadata, decoded objects and pages. An old pin
  still works at the limit. A new one requires an explicit release. Release
  is idempotent and local. Cold fallback in both the subscriber and native
  adapter now checks the inventory as it streams in, before constructing
  group masks. It stops at the file, per-file or aggregate group limit.
  This does not provide distributed pin tracking or a cap on catalog parsing.
- This assumes a trusted catalog, correct Parquet encoding statistics,
  immutable retained data and a trusted publisher. Checksums detect
  accidental damage. The manifest-list location digest is not a signature
  over the inventory. The bridge is scoped to the test namespace and has
  no remote deletion operation. Unsupported delete files, schema evolution,
  arbitrary input writers and snapshot expiry require further work.

## Building a draft during a rewrite

[Capture](benchmarks/census/ice_stage.py) checks immutable content, file IDs,
group boundaries and each dictionary on file close. It retains short
key-list segments or explicit scan markers and seals each piece. The
[handoff](benchmarks/census/ice_handoff.py) prepares posting pages and a
directory **without writing a root**. A reference to that draft is only a
hint. It binds all of the following.

- The exact parent directory digest and the target Iceberg identity, including
  its manifest-list location, generated inside the still-open transaction.
- Both additions and retirements, in canonical path order. Each file record
  includes its content-addressed path, byte length, row count, group count
  and a digest of its ordered split offsets.
- The serialized candidate directory in the same content-addressed object.
  A valid draft for a losing Iceberg commit cannot become the winner's index.

The publisher reads the **committed** catalog again and derives the delta.
A mismatch makes the draft unusable. Locally available sealed pieces can be
reused only after validation. Rebuild the other pieces from the winning
files. After losing all scratch data a failed draft costs a full build of
the new files, never a rebuild of all historical rows. Validate again and
put the snapshot root last. The reader cannot discover a draft. This is a
trusted producer optimization. A checksum and a matching descriptor cannot
prove that a malicious producer built a truthful bitmap.

[Two simultaneous compactors](benchmarks/results/census/PROTOCOL.md#when-two-compactors-write-the-same-rows)
tested the difference between a valid draft and a committed one. A wrong
candidate for the same sequence would have directed the reader to a
different group. On R2, both commit replies were hidden and the losing
draft arrived first. Rechecking the catalog limited the rebuild to the
winning file.

In the parallel variant both readers can fetch **only the committed
catalog and metadata** before the publisher is ready. A reader can
consume that hint once, for the same table, version and sequence.
A different event, release or reset discards the hint. The publisher
may fetch the draft while reading the catalog, but all checks still
precede publication. The [paired result](benchmarks/results/census/PROTOCOL.md#can-the-readers-get-ready-in-parallel)
used 20 operations per commit in both arms.

### First live large rewrite

The [fresh run](benchmarks/results/census/live-stage-large.json) closed and
uploaded 3,603,055,378 bytes in 45 new files, replacing 81 files. It checked
1,347,714,137 rows and emitted 1,439 groups. All 45 pieces were accepted.
A staged [small run](benchmarks/results/census/live-stage-small.json) preceded it.

| Interval | Wall time | Interpretation |
| --- | ---: | --- |
| First input through commit acknowledgement | 526.497 s | Full producer, including remote traffic and validation |
| Capture inside that interval | 14.420 s | Overlapped. Do not add this to producer time |
| Commit to verified publication | 1.310 s | 7 GETs, one root PUT, zero Parquet dictionary reads |
| Commit to both indexed lookups | 1.997 s | Slower of two warm readers. This is the freshness metric |
| Commit to both readers completing the SQL comparison | 3.203 s | Includes a separate follow-up query |
| Restarted reader, first indexed lookup | 0.701 s | Outside the warm measurement |

The independent build required 1,439 dictionary GETs and 89,962,251
dictionary bytes for this layout. The new publisher read 79,329 bytes
including the catalog, Avro metadata, the 9,481-byte draft and root
readback. The producer had already uploaded postings. Count that traffic
as well as producer time. This single fresh observation cannot establish a p95.

### Repeating the measurement

[stage_trials.py](benchmarks/census/stage_trials.py) checks every input
digest, actually re-encodes and verifies every row, checks the resulting
object identities via R2 HEAD and reuses the byte-identical remote bodies.
Each version gets a new Iceberg commit and a newly verified root. A reset
between trials restores the pilot's original input inventory in a separate
commit. Each reader clears its cache, pins the input snapshot and does a
warmup. The 30 timed commits exclude resets, which have separate counters.
These trials measure repeated handoff and producer work with deduplicated
uploads. They do not represent 108 GB of fresh writes. The first five
jobs have matched controls with alternating order. The per-pair overhead
is staged time divided by control time, minus one. Report the median of
these ratios and the individual pairs, since host contention can dominate
the difference.

### Keeping old commits readable without carrying every old manifest

The producer and publisher follow different paths through Iceberg metadata.
For the study's unpartitioned PyIceberg overwrite, the producer examines
existing entries both to determine what remains live and to record the
retirements in the new commit. Older lists can keep including a manifest
whose entries were **all retired by a previous commit**. A loop that sees
no live entries to remove can carry that manifest forward again. The
incremental publisher only needs the changes made by the current snapshot.

The [experimental compactor](benchmarks/census/ice_catalog.py) can
filter such historical records while preparing a new list. The
[Iceberg manifest schema](https://iceberg.apache.org/spec/#manifest-schema)
distinguishes a retired data-file entry from a file that encodes row-level
deletes. Only the former is eligible for this optimization.

1. Keep every manifest needed to describe the current commit. A reader
   starting at the parent needs the new retirements to stop using old slots.
2. For older **data** manifests require known integer counts, zero added
   and existing files and rows, and a positive count of retired files.
   Unknown counts or identity, or any evidence of live entries, retain the
   manifest. The table adapter continues to refuse delete-file inputs.
3. Only the **new** list omits the historical reference. Its original
   snapshot still points at the old list and all original objects remain
   available. A reader behind by several commits follows their original
   lists in order. Snapshot expiry is outside the study.
4. Reopen each historical version and compare the file inventory, then
   recompute the changes between every earlier version and the latest.
   The [small-table test](benchmarks/census/manifest_study.py) also reads
   all entries in every would-be omitted manifest in the control table.
   An incorrect count or a lost intervening retirement fails the run.

This is opt-in on the experimental compactor. The 30 large rewrites, SQL
bursts and producer comparisons all use the original manifest handling.
The test isolates metadata. It cannot establish savings for arbitrary
partitioned tables or table formats.

**What the reader can do on existing tables.** For a complete inventory,
the default scan, initial delta and disk-backed bootstrap now use the
same eligibility rule on the original manifest list. None changes the
stored table. A total of live files, rows and bytes must still match the
snapshot before the inventory can be used. Unknown counts force an open.
A manifest containing a row-level delete file is rejected. Combining
this shortcut with incremental change traversal raises an error. The
unpruned enumeration remains an independent control.

The [read-only R2 check](benchmarks/results/census/PROTOCOL.md#does-a-long-history-slow-down-cold-starts-or-warm-sql)
checked the actual entries in all 158 proposed omissions at version 160.
The default relies on trusted Iceberg counts and immutable metadata.
Totals alone could miss a substitution between two files of equal length
and row count. Exact membership comparisons and time travel tests
exercise that risk. They cannot authenticate an untrusted catalog.

The [manifest model](verification/README.md#skipping-old-manifests)
checks the membership and change rule for an arbitrary slice of files.
Two solvers found a counterexample to using only row counts. An empty file
can still be live. The actual rule also passed 16,000 combinations of
file statuses, summary availability, manifest type and snapshot identity.

## Who makes the SQL decision

The experimental [planner](engine/index/native-source.sh) reuses the
ZeroDuck SQL front end with a fixed schema witness. Given a statement, it
binds one signed INT32 equality on `feature_id`, with `COUNT(*)`,
`SUM(value_count)` or both. The host passes the original text again to
the stock ZeroDuck SQL reader for the selected groups. Other expressions
are out of scope. A proven miss returns zero and/or SQL NULL.

1. The catalog adapter pins the table, verifies the schema and establishes
   ancestry from committed manifests. The guest checks the target, ancestor
   and admitted directory identities before looking at postings. A missing
   root permits bounded ancestor search. With none, mark every group in the
   verified inventory mandatory. Reject bad data or exhausted budgets.
2. ZeroLang selects page bounds, probes postings, follows routing slots,
   excludes retired groups and includes mandatory ones. The host supplies
   descriptors and transports I/O. It still validates provenance and
   coalesces **index** requests. It does not parse SQL or call the reference
   selection or Parquet range planner. The test suite disables those entry
   points during the native calls. Python still drives the protocol.
3. If a configured wait costs less than the estimated avoided transfer
   and fits the remaining allowance, wait once. This heuristic uses prior
   group hits, estimated throughput and uncovered bytes. A timeout or
   notification can only prompt a recheck of the **same** snapshot. A miss
   on retry forces the conservative path. A broad key matching all old
   groups does not wait. No hint means immediate scan. The allowance limits
   the pause, not total network time. A slow backend can still delay SQL.
4. ZeroLang plans sorted non-overlapping Parquet extents, coalesces adjacent
   groups up to 8 MiB with at most 8 KiB gaps, charges each gap and rejects
   a request or byte overflow. The relay transports bytes, prepares the
   projected footer and invokes SQL. No query result can be assembled from
   a partial transfer. Timing includes planning and the final SQL binding.
5. Optional prepared execution retains one exact SQL statement and its
   validated ranges for one reader, snapshot and budget. Rebinding or
   changing any of them invalidates the handle. Each nonempty replay
   still reads all chosen ranges and runs the original SQL. The pinned
   file versions must remain immutable and retained. No plan reuse for
   lagged coverage. The ordinary CLI and existing shared control are unchanged.

### Protocol evidence

The [history audit](benchmarks/results/census/lineage.json) enumerates every
four-snapshot history of three immutable files and all 64 two-group hit
patterns across those files. All 262,144 checks exercised the actual delta
collapse and reference fallback with synthetic manifest changes. Omitting
additions or keeping retired hits would each break 121,536 checks. This
audit found an invalid second removal accepted after an add/remove pair
cancelled. Retain the last action and file identity for cancelled paths
until reconciliation finishes. Memory now scales with distinct paths
touched since the checkpoint. Also reject cycles, non-increasing sequences
and side-branch publisher events before adopting a checkpoint.

The [inductive check](benchmarks/results/census/index_lineage.json) asks a
different question. For a single path, can any further valid change break
the rule that all live matches are selected and no retired group is read?
Starting from the checkpoint, the model keeps five states. A path can be
untouched, new, removed, restored or added and then retired. The last two
cancel in the final inventory but constrain the next action. Z3 and Bitwuzla
checked initialization and preservation, each successor and six deliberate
violations. The model assumes a valid first catalog change and immutable file
identities. Dropping this premise admits a counterexample. The
[implementation test](benchmarks/census/test_protocol.py) challenges each
previously touched state with an add or remove and either a matching or
different descriptor. Four transitions succeeded and twelve were refused.
This complements the finite enumeration. It does not prove the manifest
parser or let a reader ignore the budget on the length of a history.

[Ten native instruction proofs](benchmarks/results/census/index_protocol.json)
cover signed inclusive page selection, forced inclusion, retirement, their
combined conditional execution, input frame sizes and range accounting.
[Guest integration](benchmarks/census/test_remote_sql.py) covers a missing
root, an absent key that becomes present, a timely wakeup, a lost event,
an old pin, changed physical encoding and attempted stale plan reuse. A
late response with the correct digest for the **wrong** version failed
before any query payload GET. The timeout fallback produced the right
count and sum at the exact byte boundary. At one byte less, the guest
refused the query before any payload GET. Catalog, index and footer
traffic are separate from this payload budget.

The [private R2 comparison](benchmarks/results/census/native-r2.json) used 55
matched cases plus four separate fallback checks. A forced slow-link hint
on a tiny sample exercises the wait branch. Its 1.284 s wakeup saved one
of two new groups. The 35 ms timeout read both. An all-group key waited
zero time. These are behavioral tests, not calibrated throughput predictions.

## Multiple workers, one visible directory

The [worker prototype](benchmarks/census/ice_workers.py) splits only the new
files. Each worker runs a distinct ZeroLang build process in a shared offline
Linux VM. Each task is bound to one table snapshot, the parent directory,
both sides of the committed change and a specific immutable file. Its reply
binds the ordered group runs, row counts, explicit scan markers and key-list
digests. Workers have read-only file access through the experimental adapter.
A local scratch directory has one 256 MiB job budget across all workers.

For the initial job the writer checks the file, row and byte totals before
dispatching workers. A missing or wrongly retired file must stop the job,
even if every scheduled task could succeed. The
[initial inventory tests](benchmarks/census/test_protocol.py) also vary
the row count and byte length independently. The streamed bootstrap checks
totals before yielding any partition. These checks catch discrepancies
early. The trust in file identities and the final coverage check still apply.

The publisher derives the task list again from committed Iceberg metadata.
It checks every assignment, the byte digests, the starting group, continuity,
row totals and complete coverage before sealing a candidate. Positions,
byte sizes, group and row counts must be exact integers. The position is
also part of a temporary filename. In Python `False` and `0.0` both compare
equal to `0`, yet all three yield different names. The
[receipt tests](benchmarks/census/test_workers.py) recalculate the checksum
after each change, so passing a digest check alone is insufficient.
A partial task can retry independently. An exact duplicate can reuse a
completed receipt.
A conflicting result is rejected. These checks assume trusted worker code
and an independent dictionary check during building. The coordinator does
not fetch and re-decode every dictionary again.

### Bounding concurrent reads

One worker owns a file until its response is complete or the attempt has
failed. With separate queues it verifies the file identity and layout
while its own network threads are idle. The alternate schedule charges
the HEAD and footer to the same pool as dictionary reads. It submits
only leaf requests to that pool. A waiting worker never occupies a network
thread. Each file has a separate window of up to 16 dictionary requests,
consumed in order even if the network returns them out of order.

If a read fails, cancel its pending siblings and drain its running ones
before the worker accepts a new file. Leave other files' requests alone.
The [barrier tests](benchmarks/census/test_workers.py) hold a single
shared slot during layout discovery, then interrupt one file with a
request still running. A separate file can finish after the slot is free.
The shared path also runs the ordinary retry and publication test. The
network [measurements](benchmarks/census/worker_slots.py) count calls,
average concurrent calls, peak concurrency and actual transport attempts
separately. No scheduling policy changes the digest or coverage rules.

### The stale writer race

A writer could check a separate lock, pause, lose that lock and still PUT a
stale root. [The fence](benchmarks/census/ice_fence.py) uses one conditional
record for each snapshot and layout in the study. All writers for this
experiment follow these rules.

1. Create an open term with an owner ID and work digest. On explicit takeover,
   replace the observed open record conditionally using its ETag and a new
   term. An ETag mismatch loses the election. There is no time-based lease.
2. Upload the fully verified directory as an immutable candidate. Conditionally
   replace the **same** open record with the winning content digest. A losing
   writer may have stored extra objects. It cannot seal its choice once its
   term has changed. A sealed term is final for this snapshot.
3. Read the winning record from storage. Anyone recovering the transaction
   can validate and install precisely those bytes under the create-only reader
   root. A different existing root is a conflict. Only a matching readback can
   advance the publisher checkpoint. Readers need no extra lock request.

The [private R2 race](benchmarks/results/census/worker-race.json) started two
concurrent claims. Exactly one won. A replacement preempted it before seal.
The late seal failed. Tests include a missing task, altered bytes, an expired
task from another snapshot, a lost reply, a partial task, an acknowledged
seal with no readable root and an interrupted root PUT after storage accepted
it. Three of four tasks were reused. All 11 comparisons of both engines
against full scans passed, including the original reader after an append and
a replacement. Conditional conflicts are counted as failed requests.
The race simulated failures in a test process. Durable cross-machine task
transfer, automatic failure detection and compute-node failover remain open.

### Retirement

The [retention rehearsal](benchmarks/census/test_retention.py) traverses real
packed roots, partitions and nested pages and collects the union reachable
from all retained or pinned versions. An active writer blocks collection.
Readers already pinned to an expired version finish first. New pins on that
version fail. After the last release a grace period and a second inventory
check are required. A registry generation change invalidates a stale plan.
The test physically removes only obsolete entries in an in-memory store,
then starts the remaining reader with empty caches. Shared objects survive.
No R2 delete exists. Real collection requires a complete durable lease and
root registry, protection for unfinished drafts and coordination with
Iceberg file retention. Object age alone cannot establish any of those.

The [TLA+ retirement pilot](verification/retirement/README.md) tests
what happens if a new writer can reuse a name after approval. A later
delete or delayed retry can remove an object that a newly published
root needs. Cold lookups then fail explicitly. Both layouts reproduced
this in memory. Rebuilding the same bytes under a new physical prefix
avoided the failure in these schedules. The [validation plan](INDEX-VALIDATION.md)
tracks the distributed guarantees still needed before remote deletion.

## When work overlaps

**Reader prefetch.** A reader may load the committed table pointer and
metadata while the publisher is validating the new index. It remembers one
table handle and snapshot, bound to the full event tuple. A different
event discards it. An already pinned view remains separate. The prepared
state has no index pages and cannot skip a row. A reader must still open
and check the final directory belonging to that exact snapshot. An absent
root can trigger the normal lag path. An invalid root is an error.

**Publisher prefetch.** The publisher may fetch the candidate named by
a digest at the same time as it reads the committed catalog. This is the
only speculative read. Check the ref syntax, exact object name, payload
size, digest and binding to the parent directory, committed additions,
retirements, layout and target. Only after these checks may the publisher
reuse this candidate. An unavailable or stale draft can force a rebuild.
A stale commit cannot advance the checkpoint. The
[handoff tests](benchmarks/census/test_handoff.py) corrupt the speculative
reply, substitute another digest, remove it and repeat with a valid reply.

**One reader, simultaneous requests.** [The optional transport](benchmarks/census/ice_inflight.py)
shares a download among callers only within one reader and run. Keys include
the HTTP method, canonical object, request kind, exact byte interval and
object precondition. Only allowlisted, immutable metadata qualifies.
A catalog pointer, election record and query payload always go to storage.
The in-flight map holds at most 128 entries. When full, an unrelated read
runs independently. No network operation, wait or callback holds the map
lock. A failed read wakes all current waiters. The entry is removed before
a retry, so the failure cannot act as a cached negative answer. Each consumer
still performs its own layout, identity and query checks. The request limit
is per logical query and remains unchanged even if the transport combines
requests. [Barrier tests](benchmarks/census/test_inflight.py) also exercise a
different object version, a different range, failure, retry and a saturated map.

The [three-version SQL test](benchmarks/census/test_snapshot_race.py)
blocks a real file HEAD under the sharing layer on the local R2 binding.
An append changes the count and sum from **2 and 30** to **3 and 80**.
A second query for the newer version joins the old HEAD. While both are
stalled, the writer publishes and compacts both files. A third query
finishes using just the replacement file. Both stalled statements then
return the right totals for their own pins. We also check a reader that
missed the intermediate commit, an old prepared statement and a previously
absent key. Full scans by both engines check all three versions. This
exercises real SQL and the reader cache with controlled scheduling.
It does not estimate network latency.

## From partitions to small file lists

The [optional companion](benchmarks/census/ice_lists.py) is built from the
verified directory and posting pages. Iceberg is unchanged. The producer
packs up to 64 file slices into one packet, with descriptors, physical slot
offsets, group spans and the original posting block. A packet can cover
only part of a file. A file can occur in more than one packet. The posting
block may overselect packets containing no live hit. The reader checks
actual positions. Unindexed slices have no block and remain mandatory.

1. Group four neighboring partitions into a region. Reuse a region only
   when all of its source partition identities and directory digests match.
   Rebuild changed regions from index bytes. No Parquet data is needed
   for that repacking. Large immutable regions bound incremental work
   only if the changed files remain localized.
2. Seal a compressed manifest containing the region inventories, routing
   pages and packet ranges. Bind it to the digest of the full parent root
   excluding its own back-reference. Put the companion first, verify it,
   then publish the root with the digest and compressed and decoded sizes.
   The reference is 93 bytes in the scale experiment. Old versions never
   change. A detached receipt requires a trusted handoff for that root.
3. Readers take the original route for a narrow search. If the ordinary
   selected directories exceed descriptor, group or raw directory limits,
   open the companion on demand. Validate the binding, source coverage,
   packet bounds, route slots and complete per-partition group totals.
   Verify the compressed and decoded sizes and hashes. Reject mismatched
   descriptors and incomplete downloads. As with ordinary directories,
   checking all possible postings still depends on the trusted build.
4. Charge the root, route reads and every gap between combined ranges.
   Stop before an inadmissible plan. Logical planning limits are 512
   requests and 32 MiB. Retries can increase physical operations and
   response bytes above the planned amounts. The reported network totals
   include retries. The synthetic test at 512 requests has no spare
   request capacity. The broad control is deliberately refused.
5. A reader can remember one verified set of matching locations per pinned
   view. The estimate must fit 1 MiB and the cache budget. The key, reader
   mode and budget must match. The shared control cannot seed the native
   selector. The reader repeats the native slot decision and fetches the
   projected data again. The estimate covers serialized fields, excluding
   interpreter overhead. A new version requires a new selection.

The writer checks each region against a running lower bound on the header
size and checks the final serialized and compressed sizes after placement
offsets have been resolved. Failure can leave unreferenced immutable
objects. No partial list manifest becomes a usable root. Compaction,
expiration and garbage collection must account for both kinds of object.

### Split headers and immutable versions

For a packed writer, `with_lists=True` keeps the original single header
(ZDL1). `with_lists="regional"` chooses a small root and a separate
compressed header for each four-partition region (ZDL2). A writer that
restores a regional checkpoint keeps that layout. No production CLI flag
or Iceberg table property changes. The [adapter](benchmarks/census/ice_parts.py)
owns file identities, version discovery, metadata and network I/O.
ZeroLang still builds and probes the postings. The native SQL path binds
the predicate and decides group membership and data ranges in the guest.

```text
Version 1 → root 1 → region A₁   B₁   C₁   D₁
                         ↑             ↑    ↑
Version 2 → root 2 →     A₁      B₂   C₁   D₁
                                  ↓
                         lists for new B
```

- **Build.** The input to a region is the ordered list of partition IDs
  and immutable child digests. Inserting, changing or removing a child
  changes that list. Reuse an existing header only on an exact match.
  A region that lost its last file disappears. No global repointing of
  file paths is allowed. In the diagram only B changed.
- **Publish.** Resolve posting offsets, compress the changed headers,
  pack several into one immutable object and read the new packs back.
  Check the source binding, slot coverage and all referenced ranges.
  The parent records the pack identity, offset, compressed and decoded
  lengths, digest and expected list and route counts for each piece.
  The final root adds a versioned receipt. Readers using the older
  three-field format reject an unknown receipt. A separately supplied
  draft and the elected publisher also validate every header before
  installation. This extra verification is outside the incremental
  writer timing when the writer publishes directly.
- **Read.** Use the ordinary partition route whenever it fits. When
  it cannot, admit the bound root, reserve the combined decoded header
  budget and coalesce only ranges that fit. Verify each requested
  region before consulting its lists. Missing coverage, duplicate
  responses, a checksum failure or an exceeded budget aborts the plan.
  An exact last selection can be reused only on its original pinned view.
  The helper never holds the shared cache lock across a download.
- **Retain.** A single old pack can still contain live pieces for A,
  C and D. Include these packs, their lists and their posting objects in
  each version's reachability set. The [retention test](benchmarks/census/test_retention.py)
  expires a pin, waits for the reader and grace period and removes objects
  only from a local test store. It gives no authority to delete R2 objects.

### Independent size checks

The first build partitions descriptors in a bounded temporary directory.
The default allowance is 256 MiB. Raising it for a study leaves query
limits unchanged. The flat companion has a separate 16,000,000-byte
decoded header ceiling. Each entry contains at least 88 serialized bytes
for ten integers and a digest. Each covers at most 64 file slices. Any
fully indexed packet covers at most 256 group slots.

The writer checks this conservative floor before expensive work. The
file count alone rules out a flat header above 11,636,352 files. After
partitioning, the writer can count fully indexed groups too. It excludes
unconditional partitions from the group bound so it cannot reject a
multi-group mandatory scan on that basis. With split headers the bound
applies independently to each region. A build that passes this early
check can still exceed the limit. The writer and reader check final
serialized sizes, the root, each pack and the combined headers selected
by a query separately. See the
[abstract proof](verification/README.md#reusing-subdirectories) and
[exact boundaries](benchmarks/census/test_lists.py).

## Rechecking the evidence

[protocol_audit.py](benchmarks/census/protocol_audit.py) checks the saved
measurements offline. It recomputes the distributions, paired effects,
network projections and input digests. It verifies that each run includes
its controls, the right number of files, both readers, fresh SQL work and
the required repetitions. The SQL receipts must match independently
specified keys, counts and sums for the fixtures. The audit checks snapshot
versions, first reads, warm repeats and cases with a lagging index where
recorded. Missing or contradictory observations fail the audit. Performance
targets are separate outputs. Timing misses stay in the distribution.
[Mutation tests](benchmarks/census/test_protocol_audit.py)
alter copies in memory to make sure the audit rejects inconsistent evidence.
The original collector checks the answers and selected physical rows.
Summary receipts cannot recover or independently authenticate the original
Parquet inputs or prove that the benchmark was executed as reported.
