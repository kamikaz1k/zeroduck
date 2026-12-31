# S01 and S02 · How fast can an updated index reach readers?

**A one-file addition to 409,700 real files took 83 ms to publish locally.**
A complete replacement of 3.60 GB took 42.65 seconds after Iceberg committed
the change. The first number measures a small update to a large inventory.
The second measures the work of verifying every replacement row group.
Neither is a private R2 latency measurement.

[How to run the publisher](../../remote_stream/README.md#publish-an-iceberg-change) ·
[Archived measurements](iceberg.json.gz) ·
[Offline audit](../../platforms/writer_evidence.py) ·
[Read-side experiment](relations.md)

## What a change costs

The publication flow is Iceberg commit → manifest walk → changed files →
copy-on-write index pages → a new pin. A **pin** names one immutable
version of the index. Running queries hold their original pin. A reader
that starts later can open the new one without downloading the writer's
database or rebuilding any pages. Pin distribution is explicit in this
experiment. There is one publisher with attached state and no cross-host
leader election or latest-pointer service.

The writer follows the committed parent chain. A wakeup can be late,
duplicated or missing. Within one reconciliation the writer coalesces
changes and validates the new inventory before publication. For a
removed file, its reverse postings identify which keys need edits. A
compactor can also reorder records and change row-group boundaries.
A new file therefore needs fresh coverage and range hashes. An old
posting cannot simply be redirected to its replacement.

### S01 · Physical inventory

Five initializations started with empty writer state. Each used a separate
SQL catalog snapshot in the same local Iceberg v2 history. Every file is
a distinct two-row, one-group synthetic Parquet object. Each has a unique
feature and a second feature present in every file. File count stresses
the manifest traversal and both ends of the posting distribution. Across
409,700 files there were only 276.14 MB of Parquet. This run says little
about the cost of reading hundreds of thousands of full-sized files.

| Files before append | Fresh publication | Peak writer RSS | Local SQLite | Index bytes written | Time to add one file | Pages replaced or added |
|---:|---:|---:|---:|---:|---:|---:|
| 4,095 | 4.29 s | 136.3 MiB | 5.73 MB | 534,212 | 29.45 ms | 8 |
| 4,096 | 3.60 s | 134.5 MiB | 5.74 MB | 534,291 | 28.62 ms | 11 |
| 4,097 | 3.91 s | 137.2 MiB | 5.75 MB | 534,918 | 94.10 ms | 8 |
| 40,970 | 44.28 s | 133.0 MiB | 57.16 MB | 5,341,787 | 29.39 ms | 8 |
| 409,700 | 580.17 s | 139.2 MiB | 574.26 MB | 53,424,024 | 82.76 ms | 12 |

These are individual runs under varying host load. The timer starts at
catalog refresh for an existing commit and includes export of the new
pin. Setup and independent post-run audits are outside the timer. The
384 MiB gate checks the host publisher process high-water mark. The
native child processes and OS page cache are outside that figure.
Disk state grew roughly linearly. A separate file oracle, recorded before
registration, verified every file, unique key location and common-key
posting on the base and advanced snapshots. Replaying the same snapshot
was a no-op. The original 4,096-file capture adapter remains available.

### S02 · Updates and queueing

| Change | Parquet verified | Manifest bytes read | Index pages read / written | Index bytes written | Local visibility |
|---|---:|---:|---:|---:|---:|
| Add file 409,701 | 674 B | 10,967 | 13 / 12 | 16,355 | 82.76 ms |
| Replace 32 scattered files with one | 17,505 B | 1,080,974 | 52 / 46 | 101,938 | 190.04 ms |
| Build the 81-file CELLxGENE index | 3,646,459,829 B | 39,598 | 1 / 758 | 7,616,632 | 49.19 s |
| Replace all 81 with 45 compacted files | 3,603,055,378 B | 62,318 | 2 / 432 | 4,027,609 | 42.65 s |

The partial rewrite spent more bytes reading manifests than verifying
replacement data. The full rewrite had the opposite cost. It read all
3.60 GB in 457 data requests, roughly 84 MB/s including page publication.
The old and new layouts cover the same 1,347,714,137 CELLxGENE rows,
in 2,584 and 1,439 groups respectively. These are local files linked
into a real Iceberg catalog. The compacted Parquet already existed.
The 42.65 seconds begin when the rewrite commit returns. Compaction,
notification delivery and remote uploads are outside this measurement.
The host writer peaked at 160.34 MiB. Building alongside the compactor
remains a separate [earlier experiment](../census/PROTOCOL.md#2-stage-during-compaction).

In a second test an independent producer appended one file per commit
to a 4,097-file table. Each stream intentionally suppressed every fifth
notification. The consumer has a single pending wakeup and periodically
checks the catalog. A pin can include more than one commit. Lag is the
time from commit return to the first exported pin covering that commit.

| Stream | Commits | Wakeups suppressed | Published pins | Commits/s | Median lag | p95 | Worst | Max pending |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Paced | 96 | 19 | 77 | 19.54 | 30.02 ms | 96.80 ms | 129.54 ms | 3 |
| Back to back | 96 | 19 | 70 | 32.30 | 32.38 ms | 69.63 ms | 84.70 ms | 5 |

Both streams drained. Coalescing explains how the burst can produce fewer
pins. The short tests do not establish sustained throughput, remote lag or
a service-level guarantee for large commits.

## Are the indexed reads still fast?

Both engines ran through the same four single-CPU workers and one
single-CPU coordinator, each with 256 MiB, over a local HTTPS mirror.
Each query starts with a pin and returns the checked result to the
coordinator. All 504 timed answers matched the independent expectation,
with zero object writes. The 21 cases include a new lookup before and
after publication, another lookup held on an older pin, and three
CELLxGENE queries on both layouts. Each engine ran 12 repetitions.
Numbers below are median / p95 in milliseconds. At 12 samples the
nearest-rank p95 is the slowest sample.

| Snapshot and query | ZeroDuck | DuckDB 2.0.1 | Index | Parquet | Total GETs |
|---|---:|---:|---:|---:|---:|
| New key before append | 4.20 / 5.42 | 32.32 / 55.18 | 427 B | 0 B | 1 |
| New key at 409,701 files | 29.72 / 33.06 | 63.14 / 70.79 | 9,248 B | 246 B | 9 |
| Old pin after append, known key | 31.72 / 36.93 | 63.71 / 107.05 | 15,219 B | 246 B | 9 |
| CELLxGENE selective top ten, 81 files | 214.80 / 261.85 | 322.19 / 361.04 | 385,544 B | 56.844 MB | 50 |
| Same query after rewrite, 45 files | 251.89 / 324.97 | 329.32 / 493.46 | 223,021 B | 101.014 MB | 46 |

**Fewer files increased read volume.** The same feature matched 40 groups
in either layout. Compaction reduced the request count by four, yet
those groups now cover 78% more Parquet bytes. Median total application
traffic in ZeroDuck went from 57.88 to 101.80 MB. The equivalent DuckDB
numbers were 57.88 and 101.79 MB. This includes coordinator messages.
It excludes HTTP and TLS framing and the final client download. The
new-key lookup on the largest table moved 12,168 B in ZeroDuck and
12,089 B in DuckDB.

## Reproduction and boundaries

For an offline check run `.venv/bin/python -B workspace/check.py ice-report ice-publication`.
The [scale](../../remote_stream/writer_scale.py),
[queue](../../remote_stream/writer_queue.py) and
[rewrite](../../remote_stream/writer_rewrite.py) programs use real catalog
commits. The developer commands below create **new** scratch directories.
Use the prepared ARM64 guest, original CELLxGENE files and existing local
[platform lab](../../platforms/README.md#start-a-local-lab). The large
fixture consumes over 400,000 filesystem entries. Reserve at least
36 GiB free before starting it.

```sh
source benchmarks/remote_stream/env.sh
base=.build/iceflow
.venv/bin/python -B benchmarks/remote_stream/writer_fixture.py "$base/inventory" --files 409701
for n in 4095 4096 4097 40970 409700; do
  .venv/bin/python -B benchmarks/remote_stream/writer_scale.py "$base/inventory" "$base/pub${n}c" "$n"
done
.venv/bin/python -B benchmarks/remote_stream/writer_queue.py "$base/q2-src" "$base/q2"
.venv/bin/python -B benchmarks/remote_stream/writer_rewrite.py "$base/real3-src" "$base/real3"
source benchmarks/platforms/env.sh
export PYTHONPATH="$PYTHONPATH:$PWD/.build/census/iceberg-site:$PWD/.build/census/python"
.venv/bin/python -B benchmarks/platforms/writer_trials.py "$base/icec.json.gz" --actual "$base/real3"
.venv/bin/python -B benchmarks/platforms/writer_evidence.py --pack "$base" --output "$base/replay.json.gz"
```

Original bytes, catalog credentials and temporary run directories remain
local. Historical root files require the old data objects to stay available.
Row deletes, stale metadata beyond the retained lineage, cross-host
failover, reclaiming old pages and full-service object-store timing remain
open.

