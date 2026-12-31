# Worker verification for scatter/gather, recovery and distributed reducers

[Measurements](../../benchmarks/results/scatter/README.md) · [Worker contract](../../benchmarks/scatter/README.md) · [Project verification](../README.md)

The safety goal is **one contribution per assigned batch for the original
snapshot, or no successful query**. A worker may run more than once. The
local S13 coordinator holds private state and cannot resume after a crash.
S12 adds optional recovery on the coordinator's disk. An earlier, separately
enabled experiment keeps all progress in R2 for recovery on an empty host.

## Delivery model

[Scatter.tla](Scatter.tla) abstracts three planned batches, two live slots,
two attempts per batch and two identities. A result from a different query,
plan or pin is represented by the foreign identity. A publisher may advance
the current head. A timed-out attempt can reply after a retry. A valid
out-of-order result may wait in a slot. A duplicate may be ignored.
Any unrecoverable fault can abort the unpublished query.

TLC visited **604 distinct states** in the checked configuration, generated
1,348 states in all and emptied the queue. The invariants require an ordered
prefix without duplicates, current attempts, the original pin, a bounded
number of outstanding batches and a sealed complete plan before publication.
The model records the prefix as ghost history for checking. The actual
coordinator keeps one counter and a bounded number of active slots.

| Change to the model | Expected failure |
|---|---|
| Accept a reply from a replaced attempt | Current |
| Read the new head during a query | Pinned |
| Fold a completed task again | Prefix |
| Merge past a missing task | Prefix |
| Publish before the planner seals | Complete |
| Publish with a missing task | Complete |
| Admit a third unfinished task into two slots | Bounded |

An extra run asks for a witness that success really is possible after both
a retry and a snapshot change. See the [recorded traces](model.json).
The model checks safety at these bounds. It assumes a correct planner,
trustworthy worker and correct verification of a task's identity. It makes
no liveness, durable recovery, lease expiration, storage consistency or
implementation equivalence claim.

## Recovery model

[Recovery.tla](Recovery.tla) represents two waves of two tasks, two attempts
per task, two leaders and a change to the latest snapshot. A successful
conditional head update covers a complete wave. The committed prefix
survives takeover. The new leader starts a fresh private merge. It must
replay accepted contributions in order before dispatching its next wave.
An active reservation survives a takeover and consumes attempt budget.

TLC generated 772 states, found **200 distinct states** and emptied its
queue for the checked policy. A witness reaches publication after a takeover
with pending work, replay and a change to the latest snapshot. Each of the
seven broken policies in the [saved traces](recovery.json) must fail.

| Broken behavior | Violated invariant |
|---|---|
| A former owner updates the head | Fenced |
| A superseded attempt replies | Current |
| A retry uses the newer snapshot | Pinned |
| A damaged reply passes | Intact |
| A replay repeats a contribution | Prefix |
| A seal skips work or bypasses final verification | Complete, tested twice |

The finite model assumes a correct immutable store and atomic conditional
replacement of one head. Its ghost history records task numbers, leaving
CSV, SQL semantics, hash functions, memory safety and timeouts outside the
model. It makes no liveness guarantee. Exhausting the attempt budget is a
valid reason to stop without a result. No model proves equivalence to the
Python, JavaScript or ZeroLang implementation.

[Offline controls](../../benchmarks/elastic/test_protocol.py) cover changed
definitions, ordered checkpoints, stale epochs and attempts, limited
decompression, invalid ranges, deadlines and 100 seeded restart histories.
[The earlier remote drill](../../benchmarks/elastic/recovery.py) uses a private R2
test pointer. It kills a coordinator with uploaded but unconfirmed results,
replaces a live coordinator at its final write, interrupts worker delivery
and injects damaged replies after the transport check. A separate
[two-writer probe](../../benchmarks/elastic/race.py) checks real conditional
writes, including readback after repeating a successful request.
These trials assume the pinned data and log remain available. They do
not cover independent host loss, automatic recovery or storage reclamation.

The default worker path has no recovery log. [The GET-only adapter](../../benchmarks/elastic/read.mjs)
serves pinned input ranges. Its [offline contract test](../../benchmarks/elastic/test_read_binding.mjs)
checks that malformed and non-GET requests cannot reach the bucket.
[Attached recovery](../../benchmarks/elastic/attached.py) implements the same
logical prefix with an exclusive local lock and a synced atomic rename.
The model assumes the storage primitives. It cannot establish filesystem
durability. Tests interrupt both sides of the rename, check the lock, include
abandoned files in the quota and reject damaged records. The
[process drill](../../benchmarks/elastic/disk_recovery.py) uses SIGKILL on
one host. A surviving trusted volume and the original input objects are required.

```sh
python3 workspace/check.py recovery-model
python3 workspace/check.py elastic-protocol
python3 workspace/check.py elastic-report
python3 workspace/check.py elastic-controls
```

## Packed instructions

[The proof driver](../scatter.py) reconstructs both new executables from
their literal sources, packs with the separate ZeroLang 0.17.0 toolchain
and matches full guest hashes. Z3 and Bitwuzla agreed on 42 conditions
over **19 small fragments**. Six concern the worker and thirteen the
gatherer. The 138 concrete examples evaluate the specifications. A false
claim that advancing the batch sequence leaves its number unchanged was
refuted by both solvers. [Proof receipts](../../benchmarks/results/scatter/proofs.json)

These include inherited group-slot and count arithmetic on the new binaries,
a bounded output cursor, payload length, sequence increment, NULL and scalar
counts, split-record loads and carry between the halves of a 128-bit sum.
Carry is proved modulo 2^128. The overflow branch is checked by executable
tests. The contracts assume their stated bounds and register inputs.
A successful proof does not show that every caller establishes these
premises. The [static audit](../../tests/sql/scatter_layout.py) checks
the overlays, destinations and fragment bytes separately.

## Implementation checks

[Generated fixtures](../../benchmarks/scatter/fixtures.py) exercise NULLs,
signed endpoints, per-file losers that win globally, repeated occurrences,
mandatory coverage and a second pin. The independent reference reads the
original ordered list before using the index. The small logical fixture
uses the existing multiplicity oracle. [Delivery tests](../../benchmarks/scatter/test_scatter.py)
kill a native process, drop a reply after a complete write, hold batch one,
advance a snapshot pointer, swap attempts, corrupt bytes, exhaust limits
and exercise a late failure after CSV generation. They also run the
packaged command and imported handler in separate processes. The tests
verify the ZIP contents and executable bit. They cancel after a range
read, while waiting for a silent subprocess and just before linking a
completed result. Each test checks for a missing public result and empty
temporary storage, then replays the same task successfully.
[Wire tests](../../benchmarks/scatter/test_wire.py) cover every strict
prefix of a sample frame stream, short reads, invalid counts, signed
overflow, forced merging and exact EOF. They run both programs under
768 MiB and 512 MiB virtual-address limits and check the rejection of a
byte group key. The [byte-arena branch](../../engine/MEMORY.md#local-scatter-and-gather)
has a disassembly check and runtime tests. It is outside the 19 proof
fragments. A blocked filesystem call and hard termination of a Lambda
environment still need separate tests.

## Reproduce from the project root

Use the [workspace prerequisites](../../workspace/README.md) including
the pinned TLC 1.8.0 JAR and JDK. The workspace runner selects Homebrew
OpenJDK 21 on this host. These commands leave the reference files intact.

```sh
python3 workspace/check.py scatter
python3 workspace/check.py scatter-model
python3 workspace/check.py scatter-guest
python3 workspace/check.py scatter-report
python3 workspace/check.py scatter-controls
```

Whole-reader proof is still open. No claim here applies to an untrusted
tenant, independent machine failure, remote credentials or network timing.

## Shared capacity

S17 adds a separate, bounded model of two overlapping queries.
[Shared.tla](Shared.tla) gives each query an index operation and two
independent tasks. Each task costs one or three illustrative data units.
The limits are two dispatch slots, five data units at once, five attempts
in total and twelve units charged including the index. One retry per task
is allowed within those limits. Delivery can race an earlier timeout.
An old reply cannot count for a later attempt. Tasks are bound to their
own query and both must complete before that query can publish.

[The TLC receipt](shared.json) contains two complete searches, eight
negative controls and three reachability witnesses. The ordinary policy
reached 5,996 states. Counterexamples exposed each deliberately broken
rule for slots, live data, total calls, total reads, timeout refunds,
cross-query delivery, stale replies and incomplete publication.

**A two-slot coordinator can have three outstanding remote attempts.**
Start an attempt, time it out, and dispatch two more. The timed-out
attempt may still be running. This reachable schedule motivated
`hold_uncertain=True` in [SharedPool](../../benchmarks/platforms/shared.py).
In that policy, any unconfirmed attempt keeps both reservations for the
pool lifetime. The second search covered 828 states and enforced the
remote slot and byte limits too. Both policies have paths where two
queries finish after a retry. Neither guarantees that all queries finish.

The model assumes one coordinator, atomic accounting, trustworthy worker
identity and at most one actual execution per issued attempt. It abstracts
pins and attempts as IDs, and replies as correct or foreign. It cannot
establish provider behavior, memory safety, timing, fairness under
unlimited arrivals or persistence after a coordinator crash. The
[thread tests](../../benchmarks/platforms/test_shared.py) and
[interruption experiments](../../benchmarks/results/platforms/README.md)
exercise the implementation separately. No refinement proof connects
these code paths to TLA+.

```sh
python3 -B -S workspace/check.py sharing-model
python3 -B -S workspace/check.py pool-sharing
```

## Retained read budgets

The [ledger model](Ledger.tla) bounds two owners in succession, two
slots, three attempts, five GETs, seven bytes charged and four data
bytes in flight. It separates reserving a task, sending it, losing the
reply, receiving it and replacing the process. A crash drops the old
process's knowledge of running tasks. The durable counters and occupied
slots stay in place. Late replies cannot release another owner's slots.

The [receipt](ledger.json) covers **9,060 distinct states**. The six
negative controls omit an index charge, exceed the budget, send too
early, release on timeout, reset charges, or forget reservations on
restart. Each breaks a checked invariant. One additional trace completes
new work while an earlier attempt can still be running. Completion is
possible in that example. If all slots are held, new tasks cannot run.

This abstracts a group of durable changes as consecutive reservations
without a send between them. It assumes an exclusive owner, atomic
commits, an intact filesystem and one execution per issued task. It
does not model disk rollback, torn writes, multiple active owners,
cloud billing, or the exact thread interleavings of the Python code.
[Process tests](../../benchmarks/platforms/test_budget.py) exercise the
commit boundaries, a blocked writer, invalid state and disk errors.
[Linux trials](../../benchmarks/results/platforms/README.md#what-survives-a-restart)
exercise two restarts. The finite model covers one crash.

```sh
python3 -B -S workspace/check.py ledger-model
python3 -B -S workspace/check.py pool-budget
python3 -B -S workspace/check.py pool-budget-report
```

## Confirming completion after a lost reply

An HTTP timeout leaves two questions open. Can that attempt still consume
capacity? Can its result contribute to the query? The first question is
answered by a **positive acknowledgement for that one attempt**. Only the
ordinary result verification and ordered merge answer the second.

With the optional protocol enabled, the coordinator reserves bytes, a
slot and a fresh random ticket before dispatch. A synchronous worker
remembers up to 256 recently completed tickets. On recovery, an
authenticated lookup for the original ticket can free the slot and its
in-flight byte reservation. The spent calls, GETs and bytes stay charged.
An unknown ticket, worker restart, timeout or cache eviction leaves the
reservation held. There is no expiry that can release it. A retained
pool persists the release before admitting another attempt to that slot.

[Confirm.tla](Confirm.tla) models a single endpoint, three reservations,
one send per reservation, ticket eviction, delayed or repeated
acknowledgements and up to two crashes of the sole disk owner. TLC
generated 1,938 states, visited **554 distinct states** and emptied the
queue. The [saved traces](confirmation.json) include a witness of reuse
after two restarts and counterexamples for six unsafe policies.

| Policy change | Why the model rejects it |
|---|---|
| Treat absence as completion | Outstanding work can still consume the slot |
| Forget a reservation on restart | The new owner loses protection for the previous attempt |
| Accept an unrelated ticket or reuse one | An old acknowledgement can release a newer task |
| Refund the attempt | The spending counter falls below issued reservations |
| Redeliver an old task after eviction | Work can start after the original release |

This relies on a trusted synchronous endpoint, unique tickets, a single
owner of an intact volume and a transport that never silently resends
the same call. Restrict the protocol to those conditions. It cannot
establish termination of a Lambda invocation, provider cancellation or
liveness when all available slots are held. [Linux process
tests](../../benchmarks/platforms/confirm_trials.py) complement the model.
The other models above cover the rest of the pool and the ordered result.
There is no proof that the executable implements the models.

```sh
python3 -B -S workspace/check.py confirmation-model
python3 -B -S workspace/check.py pool-budget
python3 -B -S workspace/check.py pool-controls
```

## Two-input exchange

[Exchange.tla](Exchange.tla) models the barrier between mapping and
reducing in [the dedicated pool](../../engine/sql/exchange/README.md#protocol).
It has three tasks, two pinned input versions, two attempts per task
and two reducers with up to two attempts each. Each reducer owns one
key. Two tasks contribute counts for the left table and one for the
right. One of the six pieces is empty.

| Key | Left task 1 | Left task 2 | Right task | Pairs |
|---|---:|---:|---:|---:|
| First | 2 | 3 | 7 | 35 |
| Second | 0 | 1 | 11 | 11 |

The coordinator can publish only after choosing one attempt per task
and accepting both complete reducer replies. The result must be 46.
A reader can retry before its reply is selected. A reducer can lose its
reply, discard its state and fetch again. A catalog change cannot change
the chosen versions. Losing a required piece can prevent a result.

TLC exhausted **10,576 distinct states** under the checked rules. The
[saved traces](exchange.json) include a successful execution with a
reader retry, a catalog change and a reducer retry. Nine separate
mutations violate the intended invariants.

| Mutation | What the model catches |
|---|---|
| `late_map`, `late_owner` | Accepting the earlier attempt after a retry |
| `follow` | Switching a pinned input to a newer version |
| `swap`, `duplicate_piece`, `carry` | Accumulating the wrong side, repeating a contribution or retaining counts on retry |
| `omit_empty` | Finishing after the empty piece was lost. The result could still equal 46. |
| `duplicate_owner`, `early` | Counting a reducer twice or returning a result before all reducers finish |

The abstract model assumes validated messages, fixed key assignments
and exact arithmetic. It treats a failed query as an execution that
cannot publish. It covers safety for these bounds. It does not prove
progress, the implementation, transport integrity, run ordering, actual
CPU and memory limits or recovery after losing an input host.
[Protocol checks](../../benchmarks/platforms/test_exchange.py),
[ARM64 comparisons](../../benchmarks/scatter/test_relations.py) and
[measured two-input queries](../../benchmarks/results/platforms/relations.md)
exercise the implementation separately.

Run `python3 workspace/check.py exchange-model` from the project root
to replay the positive case, all mutations and the retry trace.

## Staged merges

[Rounds.tla](Rounds.tla) narrows the question to the barrier between
batches. Two reducers see two batches from the left and one from the
right. One contribution is empty. For the first reducer the complete
counts are 5 and 7. The second sees 1 and 11. The only valid final value
is 46. The model permits a lost acknowledgement, a catalog change and
one restart from a new session while charging earlier reads.

TLC exhausted **732 distinct states** with the safety invariants enabled.
The [saved witness](rounds.json) retries a merge, advances the catalog,
loses intermediate state, restarts against the pinned input and publishes
46. Nine deliberate changes produced counterexamples.

| Broken rule | Invariant that fails |
|---|---|
| `early` discards data before all owners acknowledge | Barrier |
| `late` lets an old confirmation discard a later batch | Occupancy |
| `truncate`, `repeat`, `carry` drop, repeat or wrongly retain counts | Exact |
| `old` accepts a receipt from another session | Current |
| `follow` switches snapshots during replay | Pinned |
| `refund` returns the first execution's budget | Covered |
| `partial` exposes an incomplete result | Complete |

The model treats each owner's sorted runs as one exact total. The
implementation uses a separate interval check. Initially the prefix is
empty. Each new batch follows the last accepted ordinal. Replacing a
consecutive suffix by its exact sum preserves coverage. The owner keeps
older runs only while their widths have strictly greater bit length.
Consequently a side using positive signed 64-bit ordinals can keep at most
63 such runs. This argument assumes exact checked additions, unchanged
retained content and a complete input stream.

[Offline protocol tests](../../benchmarks/platforms/test_rounds.py)
check the implementation against 19,683 ways to cut ten consecutive
tasks or force merges, plus larger randomized widths, message mutations,
byte limits and expired state. [Guest tests](../../benchmarks/scatter/test_staged.py)
exercise native arithmetic, key selection, ordering and spill. Neither
TLC nor the instruction-level proofs establish whole-query correctness,
resource sufficiency, liveness or recovery from a dead coordinator.

Run `python3 workspace/check.py rounds-model rounds-protocol`. Add
`peer-guest relations rounds-report` to include the ARM64 guest, proof
tools and offline audit of the distributed trials.

## Reader retirement

A deployment can ask a reader to leave while it is still downloading
a batch or while the merger is using its response. Consider two mergers.
The first has finished and the second has yet to check its partition.
Acting on only the first acknowledgement can destroy the remaining
copy. An empty partition also needs an acknowledgement.

[Membership.tla](Membership.tla) explores three tasks assigned to one
address occupied by up to two successive readers. Two reducers stay up.
A withdrawal can coincide with an outstanding lease. New assignments
stop immediately. The existing reply may arrive, and each owner may
acknowledge its part in either order. The coordinator retires the source
only after the common prefix covers all its assigned tasks. The next
process has a different identity. Storage charges survive the transition.

TLC checked 266 distinct states, with 654 states generated and none
remaining in the queue. The [receipt](membership.json) includes a
success trace in which both
processes receive a withdrawal while reading, both finish their work and
the complete result is published. Each deliberately broken rule must
produce a counterexample.

| Broken rule | Invariant |
|---|---|
| Stop with an outstanding read or unconsumed counts | `Preserved` |
| Count the first owner's reply as a complete merge | `Coverage` |
| Give a draining worker a new task | `NoLateWork` |
| Accept a reply from the previous process | `Current` |
| Send the old stop signal to a replacement | `Identity` |
| Reset the read budget on joining | `Meter` |
| Return a partial answer | `Complete` |

Run `python3 -B workspace/check.py capacity-model capacity-protocol`.
The model assumes a trusted operator, ordered updates and durable
availability of the pinned owners for this query. It checks safety
in a finite abstraction. Process crashes, SQL arithmetic, network
authentication, Kubernetes reconciliation, and eventual progress
are outside its scope. The [implementation tests](../../benchmarks/platforms/test_membership.py)
exercise revision fencing, malformed files, mutation of partitions and
explicit retry budgets. The [physical experiment](../../benchmarks/results/platforms/capacity.md)
measures a different configuration with one owner and three retiring readers.
