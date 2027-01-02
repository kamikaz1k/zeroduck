# Direct SQL with bounded aggregation

[Which reader](../../../README.md) · [SQL dialect](../README.md) · [Capacity register](../../../benchmarks/analytics/CAPACITY.md) · [Measurements](../../../benchmarks/results/adaptive/README.md)

The 79,216-byte Linux ARM64 reader is the previous direct SQL build.
Select it with `ZERODUCK_SQL_READER=adaptive`. The [default reader](../external/README.md)
adds spill for exact distinct counts and byte groups. `ZERODUCK_SQL_READER=sparse` selects the previous
74,672-byte build for historical comparisons. The file list, indexed SQL
and remote readers have independent execution contracts.

An optimization may change how a query finds a key or combines its rows.
It cannot decide whether the data is legal SQL input. The reference
behavior here is exact grouping and an inner bag join over the supported
integer columns. When the table fills, try a bounded execution of the
same bound plan. Reject unsupported shapes, malformed files or exhausted
resources explicitly. A successful query must include every contribution.

## Try it

```sh
./zeroduck --scratch-mib 64 --max-replays 1 \
  -q 'SELECT customer_id,count(*) n FROM t GROUP BY 1 ORDER BY n DESC,1' \
  examples/orders.parquet
```

Use stable, trusted local Parquet files for the entire query. Each input
path contributes once per occurrence, including repeated names. A replay
reopens the same paths. Replacing or modifying a file in place can produce
a mixed snapshot. Pin immutable inputs before dispatch.

| Direct query control | Bound |
|---|---|
| `--scratch-mib M` | Combined logical length of two private, anonymous files under Linux `/tmp`. Default 256 MiB. Zero disables spilling. The parser accepts 0 through 8,796,093,022,207. |
| `--max-replays N` | Additional scan attempts after the original one. Default unlimited. Zero prevents replay. A failed wider window consumes an attempt. This is a limit on attempts, independent of bytes read. |
| In-memory key count | 131,072 non-NULL keys per table. A separate NULL slot is available. The test-only small controls use seven keys. |
| Other limits | SQL binding, input page sizes, number of paths and explicit LIMIT still have their [own bounds](../../../benchmarks/analytics/CAPACITY.md). |

The two flags apply to one direct `-q` query. The REPL uses the defaults.
The native interface is `--sql SQL BUDGET DIMENSION FILE...`. A blank
budget uses both defaults. Supply `M` or `M,N` in decimal to override them.
Use an empty dimension for single-table SQL. The wrapper may mount an
anonymous local volume for scratch in Docker. It never sends intermediate
query results to object storage. A fitting plan opens no scratch files.
The disk quota excludes filesystem overhead, output redirection and total
I/O over successive passes. Always check the exit status before consuming
CSV. Even a final delivery failure can leave a partial output stream.

## Grouped counts first

This fallback covers **one signed integer grouping key and COUNT(*)**.
The binder records the shape, ordering and limit once. The general policy
visits the original keys, checks equality and adds row multiplicities.
A small dictionary may instead count valid IDs and combine each value's
contribution in bulk. Dictionary IDs are local to a page sequence. Equal
values must still meet at the same key across files and workers.

- The key table compares the original integer after probing. Compact
  signed keys use an injective mapping in the 18-bit bucket space. Wider
  keys use high bits from a full-width multiply. Equal low bits alone can
  no longer force the same bucket. Collisions remain possible.
- An existing key can increment even at capacity. A new key in a full
  serial table flushes a sorted run, clears occupancy and retries that key.
  A full parent union similarly flushes and retries the current partial.
  Previously merged rows are already represented in the run.
- A worker can run out of space before its table is complete. The parent
  reaps **all** workers. If capacity was the only failure it discards all
  their state and replays once in serial spill mode. An I/O, format, fork
  or other execution error takes precedence. No partial worker result
  survives this transition.
- Sorted runs contain 16-byte key/count records. Merge equal keys before
  starting a count ranking or applying LIMIT. NULL has a dedicated counter.
  Both radix buffers hold the maximum **plus one** pointers. The old
  second buffer could overlap the histogram when NULL joined a full table.
  A uniform radix digit is an identity pass. Only a real scatter swaps
  the active buffer.

The [file-list reader](../stream/README.md) supplies the same run writer,
bounded fan-in merge, checked offsets and output code. Grouped DISTINCT,
text, compound keys and other aggregate states need their own semantics
before they can use an external merge. They do not silently take the
count-only fallback.

## Then aggregate joins

Only the [existing inner aggregate dialect](../README.md) is eligible.
For each non-NULL fact key, the logical result includes every qualifying
dimension row with that key. A duplicate build key may have several labels.
Equal labels can also occur under different keys. NULL join keys never
match. NULL labels share one output group.

1. **Locate the key.** A compact range can use direct offsets. Widely
   spaced keys use the shared lookup and an equality check.
2. **Choose the state.** If the mapping permits it, update one aggregate
   per output group. Otherwise accumulate per matching key and apply all
   dimension multiplicities and labels during reduction. Both choices
   preserve count, defined count, signed 128-bit sum, min and max.
3. **Admit a build.** The ordinary path builds once. A full key table,
   a full grouped dimension record log (1,048,576 rows) or too many
   output labels in the build switches to windows before facts are read.
   Large duplicate builds first count distinct labels. Repeated labels
   alone do not justify a rescan.
4. **Partition by ordinal.** Number the selected, non-NULL build rows in
   stable input order. A child processes a disjoint interval and looks
   one row ahead to detect a tail. A row-log overflow permits a wider
   window. When a later wide attempt exceeds another bound, retry at
   131,072 rows from the same starting ordinal. Never advance on failure.
5. **Publish once.** Only a successfully waited child contributes. The
   parent folds every partial into its union using the ordinary worker
   merge. If a key occurs on either side of a window cut, each matching
   pair belongs to exactly one window. Re-probing the facts is essential
   to this property.
6. **Finish once.** A full output union uses sorted 64-byte records with
   the complete aggregate state. An eight-way external merge combines
   equal keys. Checked row-count addition bounds the exact sum of signed
   64-bit measures in a signed 128-bit accumulator. A group with zero
   defined measures emits NULL sum and extrema. Projection, NULL placement
   and LIMIT happen after the global reduction.

This trades repeated reads for bounded working state. A successful
two-window join scans the facts twice and visits the dimension during the
initial build and both windows. A join whose output fits may use zero
scratch even when the dimension needs multiple passes. At very large
window counts prefer a future partitioned join. This implementation has
no cross-query cache, remote exchange or recovery ledger.

The scanner chooses its role once per scan. Its slot at SP + 984 holds
zero for an ordinary dimension build, the plan address for a fact scan
or the negated window address for a retry build. The sign distinguishes
retry state from valid user addresses in this reader. The common fact
probe reuses the loaded plan pointer. [The timing experiment](../../../benchmarks/results/adaptive/timings.md#moving-the-plan-load-out-of-the-fact-loop)
compares this choice with loading the plan again for every key.

## Audit the executable

[Source selection](source.sh) applies literal word replacements to the
pinned sparse reader and includes the existing spill routines. It checks
the old word, location and length. It never assembles instructions.
The following variants exist only for tests and benchmarks.

| Control | Difference from the default |
|---|---|
| `--general` | Use ordinary grouped probes in place of histogram, short predicate masks and defined-page hits. Use per-key join reduction. |
| `--shared` | Force shared lookup while retaining the usual choice of join reduction. |
| `--tiny`, `--tiny-general`, `--tiny-shared` | Seven keys and 32 build records. Force repeated merges and retries on small, inspectable cases. |

[Layout checks](../../../tests/sql/adaptive_layout.py) pin the image,
branch targets, capacities and exact word differences.
[Instruction traces](../../../tests/sql/check_adaptive.py) check which
strategy actually ran and inject failures. [Independent Python answers](../../../tests/sql/adaptive_cases.py)
exercise clipping, ties, NULLs, signed endpoints, repeated files, skew,
filters and split duplicates. [Guest tests](../../../tests/sql/adaptive_guest.py)
compare the same SQL against DuckDB and Iceblood and verify budget
failures. Python is outside the native query path.

[Window model](../../../verification/adaptive_model.py) and
[instruction slices](../../../verification/joins.py) verify selected
invariants. They assume, among other things, stable files, correct
filtering and valid input states. They do not prove parser correctness,
kernel behavior, crash consistency or the whole reader.
