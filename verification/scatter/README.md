# Worker verification for S13, S14, S12 and S17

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
