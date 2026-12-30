# Reproduce the bounded TPC-H study

[Scale plan](../../TPCH-PB-PLAN.md) · [Results](../results/tpch/README.md) · [Inventory](../results/tpch/sf1-reference.json) · [Proofs](../../verification/README.md#signed-keys-and-sparse-file-ids)

## Check the recorded results

Run from the project root. This check needs only the Python standard library.

```sh
python3 -B benchmarks/tpch/report.py --check
```

The [report](report.py) checks the evidence across files, including complete
rounds, lookup membership, layouts, query counts, list sizes, input totals,
read sizes, the solver control and the two different version tests. It
recalculates every timing summary from raw CSV. The native runner compares
every answer before emitting a timing. Only a new run checks the binaries
against the source data again.

## Run the DuckDB reference

The first gate is an independent SQL reference. DuckDB 2.0.1 read eight
Snappy Parquet files, executed the 22 SQL statements from its TPC-H
extension and matched its SF1 answers. This step exercises only DuckDB.

Use Python 3.12 with DuckDB 2.0.1 and its matching TPCH extension. The
runner loads the existing project copy at `.build/tpch.duckdb_extension`,
an explicit `--extension PATH`, or an already installed extension.
Automatic downloads are disabled. When setting up a new environment,
install the matching extension once with DuckDB's `INSTALL tpch` first.
Run from the repository root.

```sh
.venv/bin/python -B benchmarks/tpch/reference.py --check benchmarks/results/tpch/sf1-reference.json
```

Omit `--check` to validate answers without requiring the same reported
file sizes, SQL fingerprints and counts. Use `--save NEW_PATH` to record
an additional run. Each run uses a fresh temporary directory, a
one-thread generator, 122,880-row
groups, and a second in-memory database whose only input tables are
Parquet views. It deletes only its temporary outputs. The report contains
SQL fingerprints, column names and aggregate counts, without data rows.

## Check the index reader

**Prerequisites.** The recorded host used Python 3.12.9, DuckDB 2.0.1,
NumPy 2.5.5, PyArrow 26.0.1, Capstone 5.0.7, the usual project ZeroLang
packer and the [separate proof tools](../../verification/README.md#run-from-the-project-root).
The generated sample and binaries occupy about 850 MiB under
`.build/vm-input/tpch-small`. Allow additional scratch for data generation.
The scripts use local disk. There is no object storage client.

```bash
set -euo pipefail
bash benchmarks/tpch/pack.sh
.venv/bin/python -B benchmarks/tpch/layout.py
for stage in fixtures pages boundaries postings window; do
    .venv/bin/python -B "benchmarks/tpch/$stage.py"
done
.venv/bin/python -B verification/index_window.py --check
.venv/bin/python -B verification/index_wide.py
```

- [Fixtures](fixtures.py) writes 49 one-group files in source order.
  It checks all columns against DuckDB, the eight key relationships,
  the Q6 revenue and expected counts. It separately makes 64 modified
  files with NULLs, dictionary and plain keys and signed boundary values.
- [Pages](pages.py) emits the complete bitmap packs from the independent
  key inventory. It audits each entry, child range and sorted leaf. It
  also writes sampled paths at four depths. Only those paths are valid.
- [Boundaries](boundaries.py) creates damaged inputs, domain edges and
  57 audited snapshots of eight live files. [Postings](postings.py) uses
  real page addresses in the sparse sample to test globally numbered
  group lists. [Window](window.py) separately rewrites the two SF1 columns
  into 1,024 small files and creates a complete four-level index with a
  local map. Every original row contributes to the reference again.
- [Layout](layout.py) checks seven pinned ELF images, the normal SQL
  entry, direct branch destinations in the extensions and shared lookup
  code. [Window emulation](../../verification/index_window.py) runs the
  SQL selection hook with a constructed post-parse state and intercepts
  only its read-only file calls. The [instruction proofs](../../verification/index_wide.py)
  compare selected operations with bit-vector specifications. Use
  `--save NEW_PATH` to keep a separate receipt. The proof toolchain is
  independent of the packer used for timing.

### Repeat SQL and the component tests

Use a Linux ARM64 guest with four CPUs available, Bash, a C compiler,
GNU coreutils, a sparse-file filesystem, and the DuckDB 2.0.1 CLI at
`/store/parquet/duckdb`. In the recorded run, the guest had 8 vCPUs
and 5 GiB of RAM. Mount `benchmarks` read-only at `/scripts` and
`.build/vm-input` read-only at `/inputs`. Run in the guest, choosing
unused output directories.

```bash
taskset -c 0-3 bash /scripts/tpch/run-guest.sh /inputs/tpch-small /tmp/tpch-run-a
taskset -c 0-3 bash /scripts/tpch/run-guest.sh /inputs/tpch-small /tmp/tpch-run-b
```

The [runner](run-guest.sh) copies the sample to temporary guest storage,
verifies the executable digests, [checks the ordered files and index](admit.sh)
for each timed fixture, compiles the [timer](measure.c) and
[build clock](../movielens/meter.c), and runs the [extractors](native-check.sh),
[version and path tests](guest-check.sh) and [large file-list checks](window-check.sh).
A clean run leaves a 961-line query CSV and a 28-line component CSV including
headers. The scratch copy, including the sparse file, is removed on exit.
Each row has the same meanings and units as the [recorded CSV](../results/tpch/queries.csv).
The final guest run times all three layouts together. The 1,024-path
variant reads a sorted list of IDs. The other two use 64-bit masks.

### Optional Lance comparison

Only this test requires Lance. The recorded host already had the Arrow
and NumPy dependencies. A separate target keeps the comparison outside
the reader and out of the main Python environment.

```bash
uv pip install --only-binary :all: --no-deps --target .build/tpch-lance-py \
    --python .venv/bin/python 'pylance==15.0.0'
PYTHONPATH=.build/tpch-lance-py .venv/bin/python -B benchmarks/tpch/lance_control.py
```

[The control](lance_control.py) builds fresh temporary tables. It checks
all 200,000 masks, all 200,000 lists and both sets of nine queries, then
tests a separate append-only membership table on the changing fixture.
It includes the retained Lance metadata in storage totals, which can
vary by a few bytes. The test records `lance.json` under the sample
directory and removes only its own temporary Lance tables.

For a separate report, copy the two new CSV pairs to a new directory
and its `repeat/` subdirectory respectively. Include the sample's
`input.json`, `bounds.json`, `pages.json`, `postings.json`, `window.json`
and `lance.json`. Add the matching `sf1-reference.json`, `wide-proof.json`
and `window-reads.json` from your checks. Run
`python3 -B benchmarks/tpch/report.py --folder NEW_DIRECTORY`.
Use `--check` only for a directory that includes its own summary.

## Checks and interpretation

- Compare the full ordered result of each query with the embedded answers.
  Integers and decimals must match exactly. Compare dates and strings as
  text. For floating-point outputs only, allow relative or absolute error
  of 10⁻¹². The unaliased Q18 sum has a different display heading in the
  answer file. Only that label is normalized.
- Two consecutive clean builds agreed on **22/22**, 20,086 returned rows,
  and 323,367,421 bytes of Parquet. These are reference outputs, so the
  ZeroDuck score starts at zero verified query families.
- The two reference probes use the same LINEITEM file. The runner checks file row
  ordinals against Parquet group sizes, counts matches in every group
  and checks the sum of Q6 revenue across groups against the stored
  answer. Part 15 had 41 matches in 27 of 49 groups. Q6 had 114,160
  matches in all 49. These counts identify what an exact group index
  could skip. They measure neither elapsed time nor actual index use.
- Each column name is unique across these eight schemas. Intersect the
  pinned SQL identifiers with that inventory, ignoring string literals.
  Count each named column's compressed chunks once per query, even across
  repeated table references. This totals **1,175,167,647 bytes** or
  **3.634×** the stored size over the whole suite. This is neither measured
  network traffic nor a bound. Use physical request traces at each rung.
- At this ratio, 1 PB of stored Parquet would generate about 3.63 PB of
  reads in one suite. At 12.5 GB/s sustained that is about 81 hours of
  reads. The [R2 bandwidth limit](https://developers.cloudflare.com/r2/platform/limits/#bandwidth)
  is an upper bound shared by clients in the account. Compression, pruning,
  multiple passes, cache sharing and spill change the estimate.
- The fixed SF1 statements provide the first regression set. Do not reuse
  the SF1 threshold in Q11 for larger inputs. Validate the generated
  queries, result types, key domains and integrity before leaving small
  scales. See the [generator check](../../BUGS.md#observation--large-scale-tpc-h-generator-keys).

## How to read the larger estimates

The [capacity model](../../TPCH-PB-PLAN.md#what-the-system-has-to-move)
uses separate measurements for the suite, the data size and the proposed
index. Use decimal GB, TB and PB for network and storage.

| Estimate | Inputs and calculation |
| --- | --- |
| Data volume | DuckDB 2.0.1, SF 10,000, 10,000 children, steps 5172, 1200 and 9711. Export the six scaling tables in the layout above. Mean 367.05 MB per scale unit, including 303.85 MB for orders and lines. Dividing 10¹⁵ bytes by the mean gives SF ≈2.72 million. The same Q6 filter hit 342,434 of 18,004,628 lines across all 147 groups in these samples. |
| Index size | About six million lines per scale unit. At 122,880 rows per group, 16.35 trillion lines imply 133 million groups before file boundaries. A synthetic trial compressed sorted 8-byte part IDs and 4-byte group numbers in 2,048-entry pages with Zstandard level 1. At about 30 lines per part the trial used 3.61 bytes per line. Across 16.35 trillion lines this gives 59 TB. At 64 bytes per leaf reference, the first directory level alone adds 0.51 TB. |
| Hourly insert scenario | A 0.1% refresh adds around 16.35 billion lines. Keys occur less often within the small batch, so the synthetic update took 6.13 compressed bytes per line, about 100 GB. The estimate excludes removals, replication, routing, merge traffic and old versions. |
| Data per lookup | A widened-key Snappy projection used about 7.00 bytes per part ID, or 12.17 bytes with its price. A full key pass is roughly 114 TB. Fetching two columns from 30 groups would take about 45 MB, plus metadata and the index. This assumes the matching rows are scattered. |
| Q6 column volume | The compressed ship date, discount, quantity and extended price chunks in the SF 10,000 slices averaged about 8.01 bytes per line together. At 16.35 trillion lines that is about 131 TB for a complete scan of the four columns. |
| Index per lookup | Roughly 8 billion leaves with 512 entries per directory page require four directory levels. Four 32 KiB reads plus one typical 8 KiB leaf give 136 KiB. Caching the top two levels takes about 2 MiB and saves two round trips. File locators, catalog lookups, partial coverage, larger leaves, split keys and pending update runs increase the cost. |

The physical scale factor depends on key widths, encoding and clustering.
These synthetic index estimates assume compact group identifiers and
exclude object framing. A row group is a candidate set. Always recheck
the SQL predicate and apply visible deletions. Replace these estimates
with measurements at every scale.

## Evidence required next

Save one receipt per engine, query, scale, layout, version and repetition.
Include input manifest digest, SQL fingerprint and parameters, build hash,
node and memory limits, cache state, clock boundaries, answer checks, actual
read and write bytes, request and retry counts, peak memory, spill, exchange
traffic and explicit failure category. A refused query is never an empty
answer. The [decision criteria](../../TPCH-PB-PLAN.md#m5-choose-the-storage-backend) define
when a result counts.
