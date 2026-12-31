# Stream a pinned index into one remote SQL query

This experiment connects the [Iceberg index](../census/STUDY.md) and the
[streaming SQL reader](../../engine/sql/stream/README.md). The target is
a fixed amount of live query state as the file count and group count grow.
Time, total traffic and spill space can grow. Keep the old local reader
and the earlier research adapters as controls.

## Publish an Iceberg change

The [streaming publisher](advance.py) emits the same ZDR1 pins the reader
already accepts. It supersedes the 4,096-file **capture** step for the
supported layout. The [measurements](../results/platforms/iceberg.md)
include a 409,700-file initial inventory, a one-file update, two streams
of small commits and a 3.60 GB physical rewrite.

The smallest local example uses the prepared Iceberg environment and the
two native index builders from the [Census study](../census/STUDY.md).
Create a fresh SQL catalog once, then keep the checkpoint directory across
runs. The command prints the immutable pin path and separate counters.

```sh
source benchmarks/remote_stream/env.sh
lab=$(mktemp -d .build/ice-quick.XXXXXXXX)
.venv/bin/python -B benchmarks/remote_stream/writer_fixture.py "$lab/lake" --files 4095
.venv/bin/python -B benchmarks/remote_stream/advance.py \
  --lake "$lab/lake" --out "$lab/checkpoint" > "$lab/publication.json"
pin=$(.venv/bin/python -c 'import json,sys; print(json.load(open(sys.argv[1]))["pin"])' "$lab/publication.json")
.venv/bin/python -B benchmarks/remote_stream/cli.py \
  --pin "$pin" --iceberg "$lab/lake/data" \
  -q 'SELECT COUNT(*),SUM(value_count) FROM t WHERE feature_id=-1'
```

Expected output is `1,1`. To reconcile after a commit, a repeated event or
a periodic poll, rerun `advance.py` with the same two directories. Add
`--previous "$pin"` to require a specific starting checkpoint. A fresh
process can re-export an already committed pin after a lost reply.
Distribute the chosen pin to readers together with access to the immutable
data and index objects. A local example requires filesystem access to the
pages next to the ticket. Preserve all objects referenced by old pins
while those pins can still be read.

**Writer contract**

1. A trusted Iceberg v2 catalog provides the current snapshot and its
   parents. Events only wake the writer. The input is an unpartitioned
   table with the study's field IDs and name mapping for `cell_id`,
   `feature_id` and `value_count`, all INT32. Reject row deletes, changed
   schema, missing history and the wrong table. The local layout uses
   `data/<first two hex digits>/<sha256>.parquet` with immutable objects.
2. [Manifest streaming](stream_ice.py) limits Avro headers to 1 MiB and
   blocks to 16 MiB and 65,536 records. Catalog metadata still needs to
   fit in memory. At most 4,096 parent steps may separate the checkpoint
   and target. An expired base requires an explicit fresh checkpoint.
3. [The writer](ice_writer.py) keeps file ordinals, group masks and reverse
   lookups in SQLite on attached storage. It checks inventory totals and
   verifies all bytes of each replacement file, in ranges of up to 8 MiB.
   Native ZeroLang builds and folds postings. A group without adequate
   dictionary coverage becomes mandatory to read. Missing or damaged
   input cannot be silently dropped. The file profile allows at most
   98,000,000 bytes, 64 groups and a 65,535-byte footer region.
4. [Page updates](writer_pages.py) reuse unchanged subtrees. New pages
   are written before the checkpoint transaction commits. Export the
   immutable pin last. A failed attempt can leave unreachable immutable
   pages. This implementation does not collect them. Keep one trusted writer
   and a dedicated checkpoint for each table and storage namespace.
5. The default `--disk-mib 8192` bounds each SQLite database and
   `--reserve-mib 28672` checks free space. Leave additional room for the
   journal, temporary files and retained pages. The database and total
   index grow with the inventory. Use the [boundary tests](test_writer.py)
   and [page tests](test_writer_pages.py) to review failures and recovery.

The explicit `--publish-r2 RUN` path writes new immutable pages to the
project's existing private study layout. The local binding passed the
protocol tests. The measurements above used a local catalog and a
read-only HTTPS mirror. Direct remote publishing still needs a live run.
Queries never invoke the publisher.

## Work and acceptance criteria

1. **Pin the input.** Publish an immutable, paged view of a verified
   Iceberg snapshot. Bind the SQL predicate in ZeroLang. Check table,
   sequence, snapshot, manifest and field identity. Never turn missing
   coverage, unsupported deletes or a failed page read into an empty result.
2. **Bound the handoff.** Route pages and plan ranges incrementally.
   Limit in-flight bytes, file slots, page buffers and result buffers.
   Wait for the reader to release each file before overwriting it.
   Require a positive completion record, matching count and EOF.
3. **Verify the whole answer.** Compare counts, sums and ranked counts
   with DuckDB and independent references. Force spill. Exercise missing
   data, corrupt indexes, late failure, exhausted budgets and stale pins.
4. **Measure actual private R2 traffic.** Compare both engines with and
   without the shared index. Separate remote time, data bytes, index bytes,
   requests, resident memory and scratch. Keep the existing bucket private.
5. **Repeat the petabyte stress tests.** Scale the file inventory, posting
   length and spread of matches separately. Report which components ran over
   synthetic descriptions, which actually fetched Parquet and which were local.
   Keep the physical data small. A partial sample cannot certify a full lake.

The [dashboard](../movielens/index.html) records progress. See the
[measurements](../results/remote_stream/README.md), [memory map](../../engine/MEMORY.md#remote-index-to-streaming-sql)
and [proof scope](../../verification/README.md#remote-streaming-and-pin-checks).

## What a reader receives

The caller supplies a small, trusted receipt for exactly one table UUID,
snapshot, sequence number, manifest and field. It names an immutable
root using its SHA-256, length and R2 ETag. Distribute the receipt only
after the writer has verified the source and read the new pages back.
A reader needs the receipt and access to that private object namespace.
There is no bucket listing, live catalog walk or lookup of a moving
latest pointer in the timed query.

1. [The publisher](capture.py) admits a complete snapshot and reads its
   existing ZeroLang membership blocks. It transposes the live bits in a
   scratch SQLite database. It checks every real feature in each row group
   against the index or mandatory coverage by decoding that column
   separately. It verifies file identities and records a digest for each
   original row-group extent. This compatibility path needs a local copy
   of the input files. It inherits the 4,096-file snapshot admission
   limit and keeps publisher-side inventory state.
2. [The writer](publish.py) checks the scratch database digest, emits
   immutable pages and compares every decoded reference and posting
   with the admitted source before linking the receipt. Each posting is
   a signed key, a snapshot-local file ordinal and a 64-bit mask of row
   groups. A second stream contains mandatory groups. The file tree maps
   ordinals to immutable data identities, group offsets, counts, hashes
   and the original footer. No query answer is stored. Pinning only
   the metadata without verifying coverage could cause false negatives.
3. [The planner](../../engine/sql/remote/plan.hex) binds the SQL against
   a fixed schema witness. It checks signed directory and exact key
   bounds. Equal keys may straddle adjacent pages. The host walks the
   selected references, merges two ordered file streams, and passes
   separate indexed and mandatory bits to the planner. The planner
   selects groups and coalesces ranges while preserving the remaining
   request and byte budgets across frames.
4. [The host](query.py) fetches selected leaf pages in bounded windows.
   It verifies and consumes them in order, even if later requests finish
   first. The current leaf stays with the cursor, keeping the directory
   cache available for its ancestors. The host fetches Parquet ranges
   conditionally on the ETag, verifies each chosen extent and copies
   whole row-group descriptors into a shortened footer. Original column
   offsets remain valid in a temporary sparse file. Input holes never
   stand in for unverified groups.
   With `--prefetch-files`, the same queue can fetch ranges from the
   next files of this frame. The native planner has already accepted
   the entire frame and charged its requests. Results stay in order.
   The next response is scheduled only after the previous body has
   been verified, written and released. A slow first response can
   hold up the queue, but it cannot make the queue larger.
5. [One reader](../../engine/sql/remote/reader.hex) rechecks the SQL over
   every projected file, updates one aggregate, releases the mapping
   and acknowledges its one-based ordinal as an eight-byte little-endian
   integer. Only then may the host reclaim the file. The next file always
   has a fresh path and inode. Truncating and reusing the same path on a
   shared VM mount caused a bus error in an early run.
6. The host closes the planner successfully, checks its cumulative
   totals and sends `!N` followed by LF and EOF to the reader. Missing
   termination or a wrong count fails. A true negative uses an empty
   schema witness for SQL empty-set semantics. It fetches no Parquet.
   The reader [merges all partial counts before ranking](../../engine/sql/stream/README.md#why-a-local-top-ten-can-lose-the-global-winner).
   The CLI releases the disk-spooled CSV only after successful status,
   matching statistics and all required checks. A failed query is retried
   from the beginning with the same receipt.

The packed ZeroLang programs own parsing, predicate and group selection,
range decisions, Parquet decoding, reduction, spill, ranking and CSV
rendering. Python coordinates traversal, downloads, integrity checks,
temporary files and process I/O. The CLI runs that adapter using the
standard library with site packages disabled. PyIceberg, PyArrow,
SQLite and DuckDB are used for publication, test fixtures and controls.
The C helper measures child processes. It never reads the rows.

## Prepare a research node

Use the repository [setup](../../README.md#recreate-the-local-tools), the
[Census study dependencies](../census/README.md#private-iceberg-compaction)
and the offline Linux ARM64 Apple Containers VM named `zerolang-parquet`.
It needs the host's `.build/vm-input` at `/inputs` and `benchmarks` at
`/scripts`, both read-only, and writable scratch in `/tmp`. The control
uses DuckDB 2.0.1 at `/store/parquet/duckdb`. Run from the repository root.

```bash
source benchmarks/remote_stream/env.sh
py=.venv/bin/python
d=benchmarks/remote_stream
r=$(mktemp -d "$PWD/.build/reader-study.XXXXXXXX")
bash engine/sql/remote/build.sh --check
"$py" -B "$d/witness.py"
container exec zerolang-parquet bash /scripts/remote_stream/prepare-guest.sh
```

Try an entirely local model first. No Cloudflare account is needed.

```bash
"$py" -B "$d/model.py" --files 8192 --width 64 --fan 4 --out "$r/small"
"$py" -B "$d/cli.py" --pin "$r/small/pin" --groups 2 --stats \
  -q 'SELECT cell_id,COUNT(*) n FROM t WHERE feature_id=2 GROUP BY 1 ORDER BY n DESC,1 LIMIT 10'
```

## Run a private query

Set `ZERODUCK_R2_BUCKET` to the private study bucket and `PIN` to
the trusted receipt on this host. The [existing bridge](../movielens/r2_private.py)
uses a local Wrangler login and the cached CLI version. No public Worker
is deployed. The guest receives neither credentials nor a bucket name.
Treat both the source and receipt as trusted. Copy the receipt
out-of-band when adding readers.

```bash
./zeroduck --r2-pin "$PIN" --plan-only -q 'SELECT COUNT(*),SUM(value_count) FROM t WHERE feature_id=6975'
./zeroduck --r2-pin "$PIN" --plan-only --scan -q 'SELECT COUNT(*),SUM(value_count) FROM t WHERE feature_id=6975'
./zeroduck --r2-pin "$PIN" -q 'SELECT COUNT(*),SUM(value_count) FROM t WHERE feature_id=6975'
./zeroduck --r2-pin "$PIN" --groups-in-memory 8 --stats \
  -q 'SELECT cell_id,COUNT(*) n FROM t WHERE feature_id=2085 GROUP BY 1 ORDER BY n DESC,1 LIMIT 10'
```

The preview prints one JSON object to stdout. Its `index_gets` and
`index_bytes` report the actual HTTP traffic, including retries.
`planned_data_gets` and `planned_data_bytes` describe the selected
Parquet ranges before retries. The transport blocks Parquet reads and
both `fetched_data_*` counters must be zero. It still checks the same
transfer allowances. This operation plans the complete selection.
It cannot check the rows, predict scratch use or reuse these reads
in a later query. A second invocation reads the index again.

`--plan-only --scan` estimates the unpruned baseline from inventory
metadata. It still blocks all Parquet reads. On the local 45-file
CELLxGENE index the plan matched the recorded 498 Parquet reads and
3,602,538,986 bytes without consulting Parquet. This estimates requests
and bytes for this reader. It does not measure elapsed time. For a large
table prefer a saved inventory estimate when reading every index page
would itself be expensive.

The first SQL lookup returns `1,1` on the study's compacted snapshot. Use
one signed INT32 equality on `feature_id`. Choose `COUNT(*)`,
`SUM(value_count)`, both in that order, or one integer column and
`COUNT(*)` with `GROUP BY`. Optional count ranking uses ascending key
on a tie. Use `--stats` for JSON on stderr. `--scratch-mib 0` forbids
spill. Additional knobs are exposed by `"$py" -B "$d/cli.py" --help`.

| Resource | Ordinary remote setting | What changes with input size |
|---|---|---|
| Files per planning frame | 8, at most 64 | Frame count |
| Concurrent leaf reads | Up to 6, limited by workers and frame | Number of windows |
| Parquet transfers | 6 workers, each range at most 8 MiB | Total network time and bytes |
| Index cache | 8 pages, decoded size up to 256 KiB each | Pages revisited outside the cache |
| Open projections | Two transient file slots, optional reuse disabled | Total temporary file creations |
| Live group keys | 8,192, up to 131,072 | Run count and merge passes |
| Cumulative query budgets | 16,384 index reads or 256 MiB, 65,536 planned data reads or 8 GiB | Exhaustion stops the query |
| Disk guards | 256 MiB guest spill, 256 MiB result, 8 GiB host staging | Exhaustion stops the query |

These guards bound different resources. A key count alone cannot cap
RSS. The page and range limits count logical reads. Up to four attempts
can be made for transient transport errors. Statistics count HTTP
attempts separately. Enabling the optional immutable projection cache
limits it to 64 objects and the specified disk bytes. Repeated paths
still contribute once per occurrence. Raising cumulative limits permits
longer queries and more traffic without changing the live windows.

The `--r2-pin` CLI exposes `--reads`, `--data-mib`, `--index-gets`,
`--index-mib` and `--result-mib` as positive integers. Set them explicitly
when budgeting a large selection. Both the request and byte limits apply.
For example, `--reads 100000 --data-mib 2048` permits more small reads
than the default while reducing the cumulative data allowance to 2 GiB.
Lowering `--result-mib` bounds the host's CSV spool independently of
the guest's `--scratch-mib` for merging groups.

Files must fit the study layout of at most 98,000,000 bytes, 64 row
groups and 65,535 bytes of footer. Large physical files, deletes and
arbitrary schemas require separate work. Conditional reads and content
hashes protect the pinned bytes. They cannot establish the honesty of
the publisher. A failed or stale receipt never silently falls forward.
This reader does not process events or maintain a live catalog.

## Check correctness

```bash
ZD_GUEST_TEST=1 "$py" -B "$d/test_streaming.py" -v
ZD_GUEST_TEST=1 "$py" -B "$d/test_physical.py" -v
bash tests/layout.sh
bash tests/sql/stream.sh
"$py" -B verification/remote_stream.py --save "$r/proofs.json"
"$py" -B verification/remote_io.py --save "$r/reader-io.json"
```

The last two commands require the [verification dependencies](../../verification/README.md).
Without those tools or a bucket, check the recorded evidence using
`python3 benchmarks/remote_stream/report.py --check-dashboard`.
`python3 benchmarks/remote_stream/test_report.py` also corrupts copies
of the records to check the failure paths without contacting R2.

## Reproduce the measurements

Use a new private study directory for every campaign. These commands
continue from **Prepare a research node** above. The R2 commands incur
real storage and HTTP requests. Keep the bucket, run IDs, receipts and
the entire scratch directory private. No command here deletes objects.

### Small physical Iceberg snapshot

Set `AREA` to a completed [compaction experiment](../census/STUDY.md)
with `run`, the local `closed` files and the existing 32-partition packed
index. Sequence 2 was the 45-file replacement in this run. The offline
reference runs one DuckDB query over all original files for each case.
It never consults the index. The R2 publisher adds immutable index
objects to the same namespace. It creates a local receipt last.

```bash
"$py" -B "$d/capture.py" --area "$AREA" --sequence 2 --out "$r/source2"
"$py" -B "$d/publish.py" --source "$r/source2" --area "$AREA" --r2 --ticket "$r/r2/pin"
"$py" -B "$d/oracle.py" --source "$r/source2" --data "$AREA/closed" --out "$r/reference.json"
PIN=$r/r2/pin
"$py" -B "$d/check_limits.py" --pin "$PIN" --oracle "$r/reference.json"
remote=("$py" -B "$d/bench.py" --pin "$PIN" --oracle "$r/reference.json")
"${remote[@]}" --cases absent rare selective --runs 3 --out "$r/r2-fast1"
"${remote[@]}" --cases selective --configs zs ds --out "$r/r2-scan1"
"${remote[@]}" --cases all --groups 256 --configs zi di zs ds --out "$r/r2-common1"
"${remote[@]}" --cases absent rare selective --runs 3 --reverse --index-window 6 --out "$r/r2-fast6"
"${remote[@]}" --cases absent rare selective --runs 3 --index-window 6 --prefetch-files --out "$r/r2-ranging"
"${remote[@]}" --cases selective --configs zs ds --index-window 6 --prefetch-files --out "$r/r2-scan6"
mkdir "$r/r2-output"
for engine in zero duckdb duckbatch; do
    "$py" -B "$d/trace.py" --pin "$PIN" --oracle "$r/reference.json" \
        --case full-output --groups 256 --frame 8 --index-window 6 --prefetch-files --spool \
        --engine "$engine" --out "$r/r2-output/$engine.json"
done
```

`zi` and `di` run ZeroDuck and direct DuckDB with the same external
index. `zs` and `ds` traverse the entire pinned file tree. The SQL
predicate remains in effect for all four. The direct control stages
files first. The extra `duckbatch` control scans the same windows as
ZeroDuck and reduces its partial counts in DuckDB. It accepts only
the predefined statements. Both benchmark tools default to the
serial page schedule for comparison. The `zeroduck --r2-pin` launcher
uses up to six concurrent page reads and enables `--prefetch-files`.
The lower-level `cli.py` lets you turn off cross-file scheduling by
omitting that flag. Reuse requires the one-file schedule so that
each cache hit can be resolved before scheduling its transfers.
`check_limits.py` checks this study's exact 38-range and ten-page
budget with the public launcher, then lowers the data allowance
by one and requires an error with no CSV bytes.

### A million groups without projection reuse

The [fixture](distinct.py) writes 4,097 distinct small Parquet objects.
Every file contains 256 unique keys, one common key and one row excluded
by the predicate. The expected order has a closed form. The writer also
checks that order with a direct DuckDB scan of all the files. This
writer builds the physical file tree directly. It does not exercise
Iceberg manifest enumeration or the compatibility publisher.

```bash
"$py" -B "$d/distinct.py" --out "$r/distinct-local"
"$py" -B "$d/check_limits.py" --distinct "$r/distinct-local"
"$py" -B "$d/distinct.py" --r2 --out "$r/distinct-r2"
for v in "$r/distinct-local" "$r/distinct-r2"; do
    for engine in zero duckbatch; do
        run=("$py" -B "$d/trace.py" --pin "$v/pin" --oracle "$v/reference.json"
             --case distinct --spool --groups 128 --frame 8 --index-window 6 --engine "$engine")
        "${run[@]}" --out "$v/$engine.json"
        "${run[@]}" --prefetch-files --out "$v/paired-$engine.json"
    done
done
```

Both controls keep at most two temporary projections. With `--spool`
the trial writes the CSV to a temporary file and checks its digest a
second time after the timed query. The remote trials ran in the order
ZeroDuck, DuckDB, queued DuckDB, queued ZeroDuck. The ordinary direct
control has a 4,096-file staging guard, so the timed DuckDB trials here
use the batched control. The full-file reference scan uses a different
directory and no index.

The local boundary check first exceeds the direct control's staging
limit. It then checks for empty stdout when ZeroDuck runs out of disk
allowance during the final merge or CSV write. A last run raises each
allowance by 1 MiB and checks the entire CSV against the reference.

### A logical petabyte at supported file sizes

[capacity.py](capacity.py) builds three 80.71 MB Parquet files with
14 row groups apiece. The R2 experiment uses 12,500,000 references to
these objects. Each occurrence contributes its own rows. The directory
and postings exist in full. Repeating files keeps physical input small.
This fixture has three feature values. It cannot estimate index size
for a table with many distinct features.

The publisher checks the physical bytes, every decoded group, all
ordinal links and every key mask. At most six leaves are published
together. Parent pages use verified links in source order. A separate
DuckDB scan weights each source by its multiplicity. A closed-form
calculation checks every output row, including ties.

```bash
"$py" -B "$d/capacity.py" --out "$r/cap-smoke" --smoke
"$py" -B "$d/capacity.py" --out "$r/capacity-r2" --r2
for v in "$r/cap-smoke" "$r/capacity-r2"; do
    "$py" -B "$d/capacity_run.py" --area "$v"
    "$py" -B "$d/capacity_run.py" --area "$v" --plan
done
./zeroduck --r2-pin "$r/capacity-r2/pin" --plan-only --reads 64 --data-mib 352 \
  --index-gets 121 --index-mib 10 \
  -q 'SELECT cell_id,COUNT(*) n FROM t WHERE feature_id=-3 GROUP BY 1 ORDER BY 2 DESC,1' \
  > "$r/capacity-r2/preview.json"
```

The 8,192-file smoke run uses local storage. In both runs the
[benchmark](capacity_run.py) chooses a key in the first 64 files, a
second key spread over 64 files including the last and a missing key.
The two positive queries select equal-sized ranges with data reuse
disabled. ZeroDuck must spill, rank and return all 1,024 groups. We rotate
the order of ZeroDuck, direct DuckDB and batched DuckDB. The local
trials run once. Each R2 hit case runs three times per engine. A miss
runs once per engine.

The separate benchmark `--plan` command enumerates **every** group and compares
the total ranges, bytes and a digest of the entire ordered plan with the
audit. The allowances describe a hypothetical scan. The [index-only
transport](r2_stream_store.py) rejects every Parquet GET in this mode and the
SQL reader never starts. This measures the cost of planning a broad
query without downloading a petabyte. For the live dashboard, add
`--live` to the two R2 reader commands only.

### Petabyte file count on R2

Use a dedicated private bucket. The generator picks a new namespace
and publishes both the physical sample and the real paged index. The
2,048-file inventory leaves hold logical references to the templates.
Each reference has an explicit ordinal. The generator audits all
postings and extents before making the pin available.

This second test uses 512 MB only to calculate a file count. Actual
512 MB files exceed the adapter limit. Its tiny objects let both
engines execute SQL over every reference.

```bash
v=$r/pb-r2
"$py" -B "$d/model.py" --files 1953125 --width 2048 --fan 128 --out "$v" --r2
"$py" -B "$d/check_limits.py" --area "$v"
"$py" -B "$d/trace.py" --area "$v" --case dense --out "$r/pb-dense.json"
"$py" -B "$d/scale_plan.py" --area "$v" --replay "$r/pb-dense.json" --out "$r/pb-oracle.json"
"$py" -B "$d/trace.py" --area "$v" --oracle "$r/pb-oracle.json" --case dense \
    --engine duckbatch --out "$r/pb-duck.json"
"$py" -B "$d/trace.py" --area "$v" --oracle "$r/pb-oracle.json" --case dense-groups \
    --groups 1 --out "$r/pb-spill.json"

probes=("$py" -B "$d/bench.py" --pin "$v/pin" --oracle "$r/pb-oracle.json" --groups 4 --frame 64)
"${probes[@]}" --cases one last scatter512 local2048 scatter2048 long \
    --data-cache-mib 1 --reads 200000 --out "$r/pb-reads1"
"${probes[@]}" --cases scatter512 --out "$r/pb-uncached"
"${probes[@]}" --index-window 6 --reverse --data-cache-mib 1 \
    --cases scatter512 local2048 scatter2048 --out "$r/pb-prefetch6"
"${probes[@]}" --index-window 6 --reverse --cases scatter512 --out "$r/pb-physical6"
"${probes[@]}" --index-window 6 --prefetch-files --cases scatter512 --out "$r/pb-ranging"
bash "$d/repeat.sh" "$r"
```

The direct control reads a DuckDB list of repeated immutable paths when
reuse is enabled. For the dense comparison both streaming runners
process every occurrence in batches of up to 64. The independent
reference separately weights each template by its multiplicity. A
query with disabled reuse fetches the requested bytes on every hit.
The planner charges projected transfers before considering any reuse.

### Four directory levels on disk

```bash
v=$r/quad
"$py" -B "$d/model.py" --files 7812500 --width 2048 --fan 8 --out "$v"
"$py" -B "$d/scale_plan.py" --area "$v" --out "$r/dense-plan.json"
"$py" -B "$d/scale_plan.py" --area "$v" --replay "$r/dense-plan.json" --out "$r/quad-oracle.json"
local_runs=("$py" -B "$d/bench.py" --pin "$v/pin" --oracle "$r/quad-oracle.json" --groups 4)
"${local_runs[@]}" --frame 32 --cases one missing last scatter512 local2048 scatter2048 --out "$r/quad-small1"
"${local_runs[@]}" --frame 64 --cases long --reads 200000 --data-cache-mib 1 --configs zi --out "$r/quad-reuse2"
"${local_runs[@]}" --frame 64 --cases long --reads 200000 --data-cache-mib 1 --configs di --out "$r/quad-reuse3"
"$py" -B "$d/report.py" --collect "$r" --output "$r/measurements.json"
```

The report checks every answer and the full candidate sequence for
matched comparisons, plus limits, transport counts and memory traces.
It removes answer previews and excludes private paths and receipts. The
historical archive additionally preserves the first queue experiment
which evicted directory ancestors. Reproducing that discarded behavior
is unnecessary. Set `ZD_REMOTE_CPU` to select one of the guest CPUs.
The experiment uses the existing private [dashboard](../movielens/live.py).
Use `progress.py` to set the current step before requesting live updates.
After the complete campaign, `report.py --collect "$r" --live` refreshes
the dashboard measurements. The `--live` flag on a dense or distinct
trace also shows intermediate progress. Use
`python3 benchmarks/movielens/live.py --export "$r/report.html"` to
save a self-contained view.
