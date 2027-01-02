# Exact counts when the in-memory table fills up

[SQL subset](../README.md) · [Previous reader](../adaptive/README.md) · [Memory map](memory.csv) · [Local measurements](../../../benchmarks/results/external/README.md)

The direct SQL core is an 85,056-byte ZeroLang executable for Linux ARM64.
The [standalone CLI](../native/README.md) also handles command-line
options, wider plans and incremental, parallel spill for eligible integer
distinct counts. This page describes the sorted replay that remains
available when the partitioned path exhausts its budget. The core uses the same plans and in-memory tables as the 79,216-byte
`adaptive` reader. A capacity failure in an eligible plan can now cause a
fresh scan that sorts short runs, writes them to private local files and
merges them. The SQL frontend, grouping, spill, merge and output run in the
native executable. The benchmark code prepares files and checks answers.

## Try the two paths

Run from the repository root. Both commands return `2` on the bundled orders.

```sh
bin/zeroduck --scratch-mib 0 -q 'SELECT count(DISTINCT region) FROM t' examples/orders.parquet
bin/zeroduck --scratch-mib 64 --spill-rows 2 --max-replays 0 \
  -q 'SELECT count(DISTINCT region) FROM t' examples/orders.parquet
```

For a grouped query, replace the statement with
`SELECT region, count(DISTINCT customer_id) n FROM t GROUP BY 1 ORDER BY n DESC`.
Use `ZERODUCK_SQL_READER=adaptive ./zeroduck` to reproduce the previous behavior without
`--spill-rows`. Keep the full list of inputs and their contents stable until
the process exits. Reopening a pathname cannot verify snapshot identity.

| Control | Effect on the new path |
| --- | --- |
| No options | Use the existing fast path and eligible partition logs in the native CLI. A recoverable capacity failure permits one additional serial scan for these plans. Default local scratch is 256 MiB. |
| `--max-replays 0` | Decline a capacity retry. Applies independently of the disk allowance. |
| `--scratch-mib M` | Bound the combined live lengths of the two temporary files. The native CLI releases the incremental log first. Zero disables this spill. Rewrites over time, memory and final output have different accounting. |
| `--spill-rows K` | Start directly with bounded runs, without an in-memory attempt or second scan. Accept 1 through 1,048,576 records per run and require positive scratch. A 64 MiB staging bound can close a run earlier. |

Set these flags on one direct `-q` invocation. The prompt uses automatic
defaults. In the raw executable the limits argument is empty, `M`, `M,N`
or `M,N/K`. The last form requires both budgets. The older integer
`GROUP BY ... count(*)` and [join](../adaptive/README.md) strategies
retain their own retry rules. Forced runs reject unrelated plans.

The temporary files use Linux `O_TMPFILE`, mode 0600 on `/tmp`. That
filesystem must support anonymous files and have free space. A tmpfs can
charge memory for scratch. These queries perform **no object storage
writes**, uploads or checkpoints. Scratch is disposable and closes with
the process. Disk full, unsupported SQL or an exhausted budget is a failure.
Always check the exit status and discard stdout on failure. A late I/O
failure in a streaming output can leave a prefix.

## Correctness contract

- **Scalar count distinct** compares complete signed integers or byte
  strings across all input occurrences. A repeated value counts once.
  NULL is absent and an empty input returns zero.
- **Grouped count distinct** compares the group and signed measure
  together. The key can be signed or bytes. NULL key, zero and empty
  string remain separate. A group selected only with NULL measures stays
  in the result with count zero.
- **Byte-key and composite frequencies** add row multiplicities, including
  repeated files. Both fields of a composite key participate in equality.
  The [existing filters, projection, ordering and LIMIT rules](../README.md#what-the-planner-accepts)
  still apply. Internal comparison order does not imply SQL collation.
- Truncating a sorted list of *partial* counts would be incorrect. For
  example, a group that is second in each file can be the overall winner.
  Only finalized groups enter ranking. A ranking run can keep its best
  `LIMIT` entries because each final group occurs exactly once.
- A capacity signal from a worker does not cancel validation of other
  workers. Drain every child. A child failure, invalid input or cleanup
  failure wins over capacity. On retry discard every old contribution
  before scanning the first input again.

## Implementation map

`source.sh` appends literal words to the frozen adaptive image and checks
the expected original word at each [hook](hooks.hex). Relative offsets below
start at word 19,804. Only the five synthetic [pressure controls](controls/)
reduce table limits. They are test executables.

| Words | Responsibility |
| --- | --- |
| 0–119 | Checked I/O, comparison of full keys and stable pointer sort |
| 120–227 | Stage independent records and collapse equal members within each run |
| 228–391 | Validate record extents, advance cursors and merge generations |
| 392–575 | Count adjacent distinct members, rank final groups and render CSV or hex |
| 576–747 | Preserve decoder state and match variable-length keys to selected measure rows |
| 748–959 | Reuse the bound scan and selection without updating the full hash tables |
| 960–1199 | Determine eligibility, parse budgets, drain workers, release failed state and choose retry |
| 1200–1263 | Compact signed DISTINCT records and normalize each current head |
| 1264–1379 | Stable signed radix sort of fixed-width records |
| 1380–1459 | Divide cursor buffers by record width and select the next winning run |

The new workspace is a lazily populated 256 MiB mapping for the external
phase, **not** a total process memory limit. [Offsets and phase reuse](memory.csv)
cover the run, two pointer banks, cursor buffers, row-to-key staging and
output. The existing decoder mappings and any earlier in-memory attempt
also affect peak usage. For a workload that predictably spills, forcing
runs can avoid most of that first attempt.

The common record has a signed key at byte 0, count at 8, measure or second
field at 16, unsigned payload length at 24 and two NULL flags at 28.
A byte key follows the 32-byte header. A signed scalar distinct run uses
only 8 bytes per input member. A signed grouped distinct run uses 17 bytes
for two words and the flags. Neither requires multiplicity before ranking.
The fixed signed sort uses a sign-bit bias. Small batches and variable
records use full comparisons. Dictionary IDs never leave their dictionary.

Keys and measures can occupy different Parquet pages. A 24 MiB FIFO
carries selected labels across the column scans. It can borrow the idle
first file for complete labels and charges them to the same quota. The
space is released before merging. The 16 MiB cursor pool admits 8 to 256
runs at once depending on the widest record. At most eight use a linear
choice. Larger batches maintain a tree and update only the path of the
cursor that advanced. Extra generations alternate the two files. The last
merge feeds the consumer directly. Run count does not size a RAM array.

## Remaining boundaries

A single value still must fit the decoder and the 1 MiB byte-key limit.
A scratch budget may need space for both input and output generations
plus record framing. High entropy, wide keys and many groups cost more.
The external pass is serial. This extension does not add arbitrary
`SELECT DISTINCT`, wider SQL expressions, pooled grouped DISTINCT, or
automatic fallback from indexed SQL or the separate file-list reader.

[Native probes](../../../tests/sql/external_cases.py), [instruction tests](../../../tests/sql/check_external.py),
[static layout checks](../../../tests/sql/external_layout.py),
[six new instruction proofs](../../../benchmarks/results/external/proof.json)
and the [merge model](../../../verification/external_model.py) check different
properties. The model assumes correct decoding, immutable inputs, sorted
runs and valid I/O. The prover still stops on inline data at byte 976 in
the whole image. None of these is a whole-query proof.
