# Reproduce the five index experiments

[Targets](../../CENSUS-PLAN.md#next-goals) · [Protocol](../../INDEX-PROTOCOL.md) · [Results](../results/census/PROTOCOL.md)

## Offline checks

These commands need Python 3.12, the source tree and the archived JSON.
They use no cloud service or test corpus. A performance miss remains a
reported result. A missing run or contradictory evidence fails the audit.

```bash
python3 benchmarks/census/protocol_audit.py --check benchmarks/results/census/protocol-checks.json
python3 benchmarks/census/progress.py --check
python3 benchmarks/census/test_protocol_audit.py -v
```

The dashboard check rebuilds the charts and evidence tables from archived
measurements, even if a private scratch directory exists. It checks the
presence of all five goals and rejects a leftover estimate on a finished
run. The free-form notes and diagrams still need human review.

When collecting a new campaign, use `--directory` to select a different
results directory, `--partial` to list unfinished follow-ups, and
`--save` to write a new set of computed results and input digests.
The offline audit assumes the same corpus, scale and observation counts.
It checks recorded facts. Executing the following tests produces new evidence.

## Guest and independent checks

Start in the repository root with [the Census study inputs](README.md#input-and-staging),
the existing offline `zerolang-parquet` Apple VM, [Iceberg study dependencies](README.md#private-iceberg-compaction)
and the pinned [ZeroLang tools](../../verification/README.md). Use a separate
scratch directory. Keep the source layout, existing test bucket and archived
results intact. Read the remote section separately before starting any R2 work.

```bash
export PYTHONPATH="$PWD/.build/census/iceberg-site:$PWD/.build/census/python:$PWD/benchmarks/movielens:$PWD/benchmarks/census"
export PYICEBERG_MAX_WORKERS=6 WRANGLER_SEND_METRICS=false CENSUS_SILENT=1
py=.venv/bin/python
study=benchmarks/census
out=$(mktemp -d "$PWD/.build/census/verify.XXXXXXXX")
"$py" "$study/native_pack.py"
container exec zerolang-parquet bash /scripts/census/guest.sh native-compile
"$py" verification/index_creation.py --save "$out/index_creation.json"
"$py" verification/index_protocol.py --save "$out/index_protocol.json"
"$py" verification/index_publication.py --save "$out/index_publication.json"
"$py" verification/index_catalog.py --save "$out/index_catalog.json"
"$py" verification/index_membership.py --save "$out/index_membership.json"
"$py" verification/index_lineage.py --save "$out/index_lineage.json"
"$py" verification/index_manifests.py --save "$out/index_manifests.json"
"$py" verification/index_regions.py --save "$out/index_regions.json"
"$py" "$study/test_membership.py" --save "$out/slot-roundtrip.json"
"$py" "$study/test_protocol.py" --save "$out/lineage.json"
"$py" "$study/test_publication.py" --save "$out/publication.json"
"$py" "$study/creation_audit.py" --save "$out/creation-audit.json"
"$py" "$study/creation_stress.py" --partitions 32 --save "$out/creation-after.json"
"$py" "$study/creation_stress.py" --partitions 512 --save "$out/creation-512.json"
ML_TEST_LOCAL_BINDING=1 "$py" -m unittest -v \
  test_census test_stage test_routes test_parts test_iceberg test_capacity \
  test_queue test_traffic test_cache test_shared_audit test_part_audit \
  test_creation test_handoff test_native test_remote_sql test_protocol \
  test_workers test_retention test_lists test_publication test_producer \
  test_inflight test_protocol_audit test_membership test_snapshot_race test_manifests \
  test_compactors test_transport test_catalog_ack
"$py" "$study/read_check.py"
```

The regression suite uses a local Wrangler binding and offline Linux guests.
It expects the original study inputs and test receipts. The full decode
audit reads every original group independently. The local timing comparison
expects the [frozen comparison inputs](README.md#bounded-index-and-read-controls).
Its output goes into a new directory and it exits unsuccessfully on a regression.
Leave normal temporary-file reuse enabled for the default-path timing check.
Use `--legacy` with `creation_stress.py` for the pre-merge control.

Rehearse the two alternative schedules with the small table and one kernel.
The two reader processes have independent caches. This cannot establish
network latency on R2.

```bash
ML_TEST_LOCAL_BINDING=1 "$py" "$study/stage_trials.py" --local --shared \
  --trials 4 --ordering paired --dir "$out/rehearsal" --save "$out/overlap-local.json"
ML_TEST_LOCAL_BINDING=1 "$py" "$study/early_study.py" --local --shared \
  --pairs 2 --dir "$out/burst" --save "$out/early-bursts-local.json"
```

### How update size and placement interact

The [scale experiment](scale_change.py) writes temporary **index** objects
to the local filesystem, discards them at exit and keeps small JSON
measurements. It uses the offline VM. Supply a fresh output name per run.
No R2 credentials or Parquet inputs are needed for the disk experiment.

```bash
for size in edge large; do
    "$py" "$study/scale_change.py" --profile "$size" --save "$out/change-$size.json"
done
for size in smoke double; do
    "$py" "$study/scale_change.py" --profile "$size" --extra-spill --native --save "$out/change-$size.json"
done
for size in smoke quad; do
    "$py" "$study/scale_change.py" --profile "$size" --extra-spill --native --regional --save "$out/regional-$size.json"
done
"$py" "$study/scale_r2.py" --save "$out/change-local.json"
"$py" "$study/scale_r2.py" --regional --save "$out/regional-local.json"
```

Each run tries the normal scratch limit first. `--extra-spill` permits
a second attempt with space for exactly the synthetic descriptors after
a real refusal. It leaves the 16 MB decoded directory, 32 MiB query
and 512 request ceilings untouched. `smoke` exercises the disk sequence
on 2,048 descriptors. The two local store rehearsals use temporary
Wrangler bindings. Use a scratch volume with several GB free for the
largest case. It first groups 7,812,500 records in 1,015,625,000 bytes,
then writes index objects into the same temporary directory.

`--native` binds the SQL and checks the exact file masks and ranges
against the independent slot locations. Each selected group is assigned
an illustrative 2,517,820-byte extent. No data is downloaded. With
`--regional`, the study also constructs the original flat list directory
from the same immutable partition objects, without publishing a second
root. The flat control charges only its own repacking operations. The
regional run adds a key with 128 hits. The source blocks are identical
for both encoders within that run.

We reuse the same original index for each trial. The row groups of each
replaced file appear in reverse order under a new name. All affected
groups must be mandatory while behind. After publication, the key that
was in the first group must select the fourth. The original reader must
continue to select the first group. The disk study includes an extra key
with exactly 512 hits independent of partition count. The remote study
uses the original synthetic key distribution unchanged.

## Private R2 and separate readers

Use the same private benchmark bucket and Wrangler setup as in
[private compaction](README.md#private-iceberg-compaction), including the
107 content-addressed source files. Use a new dedicated table for the trials.
They create real Iceberg commits and new immutable objects, keep old versions
and incur transfer, operation and storage costs. The fresh pilot uploads
3.60 GB of Parquet and reads back real data for the full-scan comparison.
The remaining large trials reuse the same committed file bodies.
No event daemon, bucket-wide scan, credentials in the guest or R2 cleanup
is involved. The catalog and conditional-write adapter run on the host.
One publisher kernel and two offline reader kernels share the same Mac and link.

```bash
bash "$study/nodes.sh" prepare
bash "$study/nodes.sh" start reader-a reader-b
"$py" "$study/native_pack.py"
"$py" "$study/live_commits.py" --r2 --save "$out/live-pilot.json"
"$py" "$study/stage_bench.py" --r2 --full --dir "$out/small"
area="$out/large"
"$py" "$study/stage_bench.py" --r2 --full --large --dir "$area"
```

Each pilot produces a `result.json`, an opaque run identifier, and for
the large job, closed outputs and a verified selection oracle. Keep the
run identifiers, private receipts and closed files local. Only the
sanitized result belongs in the report. The main guest remains available
after stopping the two test VMs.

### Read a pinned version with SQL

Use the large study's private area and a working, read-only query on the
compacted version. The initial snapshot has sequence 1. The first published
rewrite has sequence 2. Omit the sequence for the current version.

```bash
q='SELECT count(*), sum(value_count) FROM t WHERE feature_id = 6975'
"$py" "$study/native_cli.py" --area "$area" --sequence 2 --reuse --sql "$q" --sql "$q"
```

The aggregate is `1,1` on this slice. There is no special case for that key.
We reran this exact command after all 30 rewrites and the eight SQL bursts.
Snapshot 2 was still readable. Both responses reported one group and
2,517,820 data bytes. The first query needed three index GETs after
admission and the second needed zero. Its single data GET confirms that
a prepared query still fetched the rows.
The experimental guest supports signed INT32 equality on `feature_id` with
`COUNT(*)`, `SUM(value_count)` or both. It validates the version, selects
groups and plans data ranges. Python handles the Iceberg catalog, metadata,
projection framing and transfers. The C pipe carries bytes and starts the
planner and existing SQL executable. The shared controls instead let the
adapter select the files for both engines. These are private experiment
commands. The public CLI does not open an Iceberg URL directly.

`--scan` deliberately bypasses pruning and can download gigabytes.
`--reuse` requires identical SQL, snapshot, budget and connection. A
missing current root can use a verified ancestor. To supply a bounded
wait hint, add `--predicted-ms 3000 --allowance-ms 10000`. A timeout
requires another check or coverage of the newly added groups. The allowance
limits the wait, so a complete query can still take longer. No partial answer
is valid after an unsupported input or a budget error.

### Measurement order

Run these sequentially. A trial performs a separate reset commit to
restore the validated input set. A second writer must not modify the test
table during a series. A failed attempt remains a failed observation.
Use unique output paths. The current default shares the file name computation
between the producer and capture. The original 30-run evidence predates
that change. Use `--separate-names` to repeat the original two naming passes
with the new timing counters. Neither mode skips content checks.

```bash
"$py" "$study/stage_trials.py" --dir "$area" --trials 30 --controls 5 --ordering serial --separate-names \
  --save "$out/live-stage-trials.json"
"$py" "$study/early_study.py" --dir "$area" --pairs 4 --save "$out/early-bursts-r2.json"
"$py" "$study/worker_study.py" --area "$area" --r2 --limit 16 --workers 1 2 4 \
  --repeats 3 --save "$out/worker-fixed.json"
"$py" "$study/worker_study.py" --area "$area" --r2 --limit 16 --workers 4 \
  --repeats 1 --load 60 30 10 0 --arrivals 5 --save "$out/worker-arrivals-r2.json"
"$py" "$study/worker_study.py" --area "$area" --r2 --limit 16 --workers 1 4 \
  --continuous --save "$out/worker-continuous-r2.json"
"$py" "$study/stage_trials.py" --dir "$area" --trials 24 --prepared --ordering paired \
  --save "$out/overlap-r2.json"
"$py" "$study/stage_trials.py" --dir "$area" --trials 6 --controls 6 --ordering overlap \
  --save "$out/producer-recheck.json"
bash "$study/nodes.sh" stop reader-a reader-b
"$py" "$study/worker_slots.py" --area "$area" --save "$out/worker-slots-local.json"
"$py" "$study/worker_slots.py" --area "$area" --r2 --save "$out/worker-slots-r2.json"
```

The paired order alternates which mode goes first. For the producer
recheck, `--ordering` selects only the post-commit handoff. The producer
clock stops at the commit acknowledgement. The prepared handoff comparison
uses previously closed outputs. It cannot measure re-encoding time.
Worker jobs rebuild the entire 45-file index independently for every
accepted arrival. They read R2 but fold, publish and probe in memory.
Omit `--r2` for a separate local worker replay. In the last two experiments,
each of six rounds uses one of the six possible orders of three layouts.
One worker has 16 slots, four workers have four slots each, or four workers
share all 16. Count concurrent requests from the start to the end of
the call, including any transport retry delay. This is measured at the
adapter, without access to packet timings. Each layout must use exactly
45 HEADs, 45 footer ranges and 1,439 dictionary ranges per job before
retries. Compare the two four-worker times within each round and retain all
runs. This costs another 1.67 GB of R2 downloads, about $0.010 in operations
at the study rates before retries, plus setup.

The shared pool qualified for a separate test without pauses between
jobs. Use the same pinned inputs. The following R2 check costs another
1.67 GB before retries and about $0.010 in adapter operations. Each clock
covers three consecutive jobs. Keep the order of blocks A, B, C, C, B, A,
with A one worker, B four fixed queues and C a pool shared by four workers.
Report the time saved in both B/C pairs and divide total groups per mode by
the time for both whole blocks. Do not pool with isolated jobs.

```bash
"$py" "$study/worker_slots.py" --area "$area" --continuous --save "$out/worker-blocks-local.json"
"$py" "$study/worker_slots.py" --area "$area" --continuous --r2 --save "$out/worker-blocks-r2.json"
```

### Two competing producers

These tests use two independent drafts on the same eight-row table.
The recipes with `--r2` write one small private test table. Both catalog
PUTs use the same parent ETag. The test suppresses the two results at
the adapter after the store has processed them. It recovers the commit
by reading the catalog. The regular unit tests also exercise delivery
of the original acknowledgements. Neither test requires two reader VMs.

```bash
ML_TEST_LOCAL_BINDING=1 "$py" "$study/test_compactors.py" --save "$out/compactors-local.json"
"$py" "$study/test_compactors.py" --r2 --save "$out/compactors-r2.json"
```

### Losing a reply inside the transport

Run on two independent tiny tables, one with the local binding and one on
R2. The adapter simulates a timeout after each of three physical catalog
writes. It also runs an independent append just before or just after the
contested write. Each test retains six data files. Only five are committed.

```bash
ML_TEST_LOCAL_BINDING=1 "$py" "$study/test_catalog_ack.py" --save "$out/catalog-local.json"
"$py" "$study/test_catalog_ack.py" --r2 --save "$out/catalog-r2.json"
```

### Separate manifest growth check

Use two new, tiny tables per invocation. The two arms use the same
Parquet contents. This isolates metadata and does not use the 3.60 GB
table or modify any prior version. Each run compares old pins and
increments at the end. The additional SQL checks run after the metadata
clocks stop. They compare the exact old, lagging, current and freshly
rebuilt file selections on the same rows. The third command writes to
two new isolated tables on private R2.

```bash
ML_TEST_LOCAL_BINDING=1 "$py" "$study/manifest_study.py" --save "$out/manifest-local.json"
ML_TEST_LOCAL_BINDING=1 "$py" "$study/manifest_study.py" --sql --save "$out/manifest-sql-local.json"
"$py" "$study/manifest_study.py" --r2 --sql --save "$out/manifest-r2.json"
```

The independent **read-only** comparison below uses the unmodified history
of the large table after the producer study. It requires a head with the 45
replacement files and at least 100 versions. It inspects every proposed
omission and uses the stock table scan planner for an independent inventory.
The local command constructs a six-change fixture through the test binding.

```bash
ML_TEST_LOCAL_BINDING=1 "$py" "$study/history_scan.py" --save "$out/inventory-local.json"
"$py" "$study/history_scan.py" --r2 --area "$area" --save "$out/inventory-r2.json"
"$py" "$study/shape_study.py" --r2 --area "$area" --save "$out/shape-r2.json"
"$py" "$study/prepared_study.py" --r2 --large "$area" --head --repeats 12 --save "$out/prepared-head.json"
```

Keep this head fixed between these commands. The size check reads the
81-file parent and its 45-file replacement. It tests the exact temporary
file budget and one byte less in local storage. The last R2 command checks
the ready index directly, without enumerating the files. It repeats the
selective SQL from version two, only using the index at the newer pin.
The earlier large full-scan control stays separate.

### SQL controls, publication and file lists

```bash
"$py" "$study/native_study.py" --r2 --repeats 12 --save "$out/native-r2.json"
"$py" "$study/prepared_study.py" --r2 --repeats 12 --save "$out/prepared-r2.json"
"$py" "$study/prepared_study.py" --r2 --large "$area" --repeats 12 --save "$out/prepared-large.json"
"$py" "$study/test_workers.py" --r2 --save "$out/worker-race.json"
"$py" "$study/test_workers.py" --r2 --lists --save "$out/worker-lists.json"
"$py" "$study/list_movielens.py" --save "$out/lists-movielens.json"
"$py" "$study/list_movielens.py" --regional --save "$out/regional-movielens.json"
```

The first two SQL runs compare both engines scanning and using the shared
adapter, with a separate native selection path. The large prepared replay
compares the three indexed paths to the independent full scan from the
fresh pilot. The MovieLens check requires retained local MovieLens columns.

The [prior synthetic R2 directory](README.md#partitioned-directory)
created with `part_scale.py large --remote` is required below. These
measurements read index metadata. They never generate a petabyte of rows.

```bash
receipt="$out/lists.private.json"
"$py" "$study/list_study.py" --receipt "$receipt" --save "$out/lists-large.json"
"$py" "$study/list_study.py" --receipt "$receipt" --sweep --save "$out/lists-sweep.json"
"$py" "$study/list_study.py" --receipt "$receipt" --embedded --save "$out/lists-embedded.json"
"$py" "$study/scale_r2.py" --r2 --receipt "$receipt" --save "$out/change-r2.json"
"$py" "$study/scale_r2.py" --r2 --receipt "$receipt" --regional --save "$out/regional-r2.json"
"$py" "$study/scale_r2.py" --r2 --receipt "$receipt" --save "$out/flat-replay-r2.json"
"$py" "$study/scale_r2.py" --r2 --receipt "$receipt" --regional --save "$out/split-replay-r2.json"
```

The final four commands compare eight replacements inside one region and
eight spread across different regions. Each starts with the same embedded
directory. Regional runs additionally convert its header once. Conversion
reuses every region and touches only index metadata. The deliberately
repeated runs hold object existence constant. Each duplicate conditional
PUT on replay requires a HEAD to verify the existing bytes. The operations
are charged even when a PUT left no new object. All writes are immutable
`.idx` objects under the private prefix. No table pointer changes.

The report generator consumes sanitized results from the archive.
`"$py" "$study/progress.py"` refreshes the evidence tables. The phone view
uses the existing private dashboard. For an offline copy run
`"$py" benchmarks/movielens/live.py --export "$out/report.html"`.
