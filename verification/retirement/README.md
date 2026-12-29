# Can cleanup break a newer index?

This [validation pilot](../../INDEX-VALIDATION.md) uses TLA+ to study how
an object approved for deletion can become reachable again. It checks
a proposed operating model and replays two schedules on an in-memory
store. No remote cleanup is enabled.

[Model](Retirement.tla) · [TLC results](model.json) · [Local replays](replay-results.jsonl) · [Reproduce](#reproduce-the-pilot)

## A schedule worth testing before enabling deletion

A snapshot is a version of the table. A reader pins a snapshot so the files it is using stay available. The index stores many reusable pieces under names derived from their bytes. Identical bytes can produce the same physical object name even after a full rebuild.

The [offline registry](../../benchmarks/census/ice_retention.py) checks the live roots and reader pins, waits through a grace interval and checks again. A writer that starts **before** confirmation invalidates cleanup's old plan. The [existing test](../../benchmarks/census/test_retention.py) removes entries from a dictionary **after** confirmation returns. It assumes the writer stays quiet through removal. Here is what happens if a deployment keeps only the two checks and drops that assumption.

```mermaid
sequenceDiagram
    participant G as Cleanup
    participant S as Object store
    participant W as Publisher
    participant R as Cold reader
    Note over G,S: A has expired. B no longer needs X.
    G->>G: Check twice and approve removing X
    W->>S: Reuse X for new snapshot C
    W->>S: Publish C pointing to X
    G->>S: Apply earlier removal of X
    R->>S: Open C and fetch X
    S-->>R: Missing object
```

A second schedule finishes the initial deletion before C starts, then delivers a delayed retry against the old name. It has the same outcome. This is a deliberately injected duplicate. No such failure was observed on R2. Strong consistency of individual operations is compatible with this order. See [R2's consistency rules](https://developers.cloudflare.com/r2/reference/consistency/).

### What ran

[TLC](https://github.com/tlaplus/tlaplus/releases/tag/v1.8.0) checked [a small design](Retirement.tla) with two potential readers, one object that can be reused, one new publication, one cleanup pass, a possible delayed retry and an uncertain seal. A seal fixes which candidate can become visible. No SQL, clock, real object store or unbounded workload is inside the model.

| Policy | Observed in TLC |
| --- | --- |
| Confirm, then allow reuse before physical deletion | Seven transitions can leave C referencing a missing object. |
| Block reuse until one acknowledged delete, with no delayed duplicate | Safety and eventual completion held in 47 reachable states. |
| Same policy with an outstanding retry | Eight transitions suffice to break C. |
| Permanently retire the old physical name at confirmation and use a fresh one if needed | Safety and eventual completion held in 56 reachable states, including the possible retry. |

Nine configurations ran twice with identical summaries. Five found expected counterexamples, two completed without a violation, and two deliberately false assertions confirmed the search reached the intended situations. The negative controls also demonstrate what happens when the system forgets a pin, forgets a sealed candidate or relies on a recovery worker that might never run. No state count is a probability or a coverage percentage of the implementation.

[The local replay](replay.py) takes the two publication failure schedules from the saved trace. It collapses staging, sealing and publication into one call to the existing packed writer, which exercises the ZeroLang guest. Each variant uses a fresh dictionary, synthetic descriptors and keys, the actual retention registry and a cold index lookup. We checked both the flat and split list layouts. No Parquet SQL or network request is part of this replay.

| Order | Incremental, same names | Full rebuild, same names | Full rebuild, fresh prefix |
| --- | --- | --- | --- |
| C before confirmation | Stale plan refused, lookup succeeds | — | — |
| One deletion completed before C, no duplicate | Lookup succeeds | — | — |
| C after confirmation and before deletion | 3 missing | 3 missing | 0 missing, lookup succeeds |
| Late duplicate after C | 3 missing | 3 missing | 0 missing, lookup succeeds |

Both layouts gave the same eight outcomes. All **16 cases** repeated identically. The test deliberately produced eight cold lookup failures, all explicit missing-object errors. It produced no silent wrong answer. The other eight returned the exact expected groups. The middle snapshot B stayed readable. A missing index object can make a query unavailable. Treating that error as proof of zero matches would create an answer error too.

The fresh prefix is an experimental control. It rebuilds all of C in a separate namespace in the same store and supplies that location to the reader. Building everything twice would be costly. For a service, keep sharing live pieces and give only newly recreated retired objects a fresh physical generation. At this boundary the expected cost is one extra stored copy per reused piece until the old generation is collected. The fixture needed three new names. There is no production cost measurement.

**The missing implementation contract** is a durable decision that orders writer claims, active readers, sealed candidates and retirement. If a writer wins first, cleanup must preserve its objects. If retirement wins first, no writer or stale publisher can ever point a new root at that retired physical name. This has to survive a restart and late operations. Merely adding a longer grace period cannot enforce it. A permanent reservation also needs a way to bound its own metadata. Immutable generation namespaces with a durable retirement watermark are one design to evaluate. Keep Iceberg data-file retention and index retention coordinated.

## What remains open

The [five-phase plan](../../INDEX-VALIDATION.md) tracks independent SQL
answers, a larger TLA+ model, execution traces, host failures and shadow
reads. The [protocol](../../INDEX-PROTOCOL.md#retirement) documents the
existing rehearsal. The registry currently uses one process lock and a
single epoch. Writers must stay quiet through physical removal.

## Model assumptions

Old readers acquire pins atomically before expiry, and the registry knows all pins. The model groups writer registration with binding an object name. It assumes the registry can make that choice atomically with respect to retirement, and that published references are immutable. A lost seal can be recovered. The model has one possible duplicate deletion, one new writer and no arbitrary stale coordinator. Reopening retired generations, unbounded histories, unreliable clocks, leases and a real distributed registry are outside the model.

Progress requires eventual expiry, eventual release of readers, fair execution of enabled writer and cleanup steps and fair recovery of an uncertain seal. It gives no wall-clock deadline. In the two public failure cases the checker deliberately omits the stricter draft invariant to expose the later failure of an already visible root.

## Reproduce the pilot

The [runner](check_retirement.py) needs Python 3.10+, Java (tested on 21)
and the [official v1.8.0 JAR](https://github.com/tlaplus/tlaplus/releases/tag/v1.8.0).
It checks the expected JAR digest, runs each configuration in a fresh
temporary directory and compares the results with [model.json](model.json).
The model check works offline once the JAR is present. From the repository
root, use the following commands. If Java is outside your path, set
`JAVA` to the executable.

```sh
pilot=verification/retirement
mkdir -p .build/tla
jar=.build/tla/tla2tools-1.8.0.jar
test -f "$jar" || curl -fL -o "$jar" \
  https://github.com/tlaplus/tlaplus/releases/download/v1.8.0/tla2tools.jar
python3 "$pilot/check_retirement.py" --java "${JAVA:-java}" \
  --jar "$jar" --check "$pilot/model.json"
```

To repeat the optional [adapter check](replay.py), use the existing ZeroDuck [offline guest and dependencies](../../benchmarks/census/STUDY.md#guest-and-independent-checks). The test stores only index objects in memory. It uses no remote endpoints.

```sh
pilot=verification/retirement
mkdir -p .build/tla
export PYTHONPATH="$PWD/.build/census/iceberg-site:$PWD/.build/census/python:$PWD/benchmarks/movielens:$PWD/benchmarks/census"
export PYICEBERG_MAX_WORKERS=6 WRANGLER_SEND_METRICS=false CENSUS_SILENT=1 ML_TEST_LOCAL_BINDING=1
.venv/bin/python -B "$pilot/replay.py" > .build/tla/checked-replay.jsonl
cmp "$pilot/replay-results.jsonl" .build/tla/checked-replay.jsonl
```

The 16 JSON records include deliberate failure cases. Success means every
schedule produced its expected result, including the missing-object errors.
