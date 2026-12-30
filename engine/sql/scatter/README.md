# S13 · Partial and final aggregation

[CLI](../../../benchmarks/scatter/README.md) · [Static audit](../../../tests/sql/scatter_layout.py) · [Proofs](../../../verification/scatter/README.md)

[The source script](source.sh) checks old words and overlays literal words
on the [streaming reader](../stream/README.md). It never assembles or
generates instructions. `bash engine/sql/scatter/build.sh --check` packs
both images and checks their digests. These are separate from the default
SQL executable.

The worker receives a counted list of immutable projected files and the
original SQL. The coordinator invokes the existing [zero planner](../remote)
before issuing tasks, so the supported projections are narrower than the
streaming reader's grammar. Neither executable is a standalone validator
for arbitrary SQL or untrusted Parquet.

## Wire format

All fields are little-endian 64-bit words. Each worker writes one body.
The header is 48 bytes. The transport treats it as opaque.

| Body | Word 0 | 1 | 2 | 3 | 4 | 5 | Tail |
|---|---:|---|---|---|---|---|---|
| Scalar | 1 | 0 | Matched row count | Non-null measure count | Sum low | Sum high | Empty |
| Grouped | 2 | Number of non-null keys | NULL key count | 0 | 0 | 0 | Sorted key/count pairs |

The sum is a signed two's-complement 128-bit value. A zero valid count
requires a zero payload and allows a NULL sum in SQL. A grouped body has
one strictly ascending signed key and a positive unsigned count per pair.
The [worker](partial.hex) reuses the final sorted run or sorted in-memory
keys. It disables local ranking and sends the NULL bucket separately.

The [gatherer](gather.hex) binds the same SQL using a counted list with one
hash-pinned empty Parquet witness. The binary stream follows its newline.
Each frame is `(task number, length in bytes)` followed by that body.
Numbers must start at one and advance consecutively. A final
`(0, number of tasks)` plus exact EOF is mandatory, even for zero tasks.
The body kind must agree with the bound plan. The gatherer checks sum and
count overflows, group alignment, wire order and final cardinality of the
task stream. The original spill path combines complete multiplicities
across runs. Only the final ranking can truncate to the requested limit.

The host checks identity, file and byte budgets, worker status, integrity
and ordered coverage. The final trailer is withheld until every digest
matches. A complete frame alone cannot commit a SQL answer. The CPU
contracts cover selected fragments with explicit preconditions. The
[executable wire tests](../../../benchmarks/scatter/test_wire.py)
exercise malformed input and overflow branches separately.
