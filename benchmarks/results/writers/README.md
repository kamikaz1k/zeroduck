# Reordered Parquet footers

The [v31 table reader](../../../engine/table.hex) reads all 14 variants
that [v30](../../../engine/table-v30.hex) rejected. The [comparison](variants.csv)
uses a two-column filter and an independent nullable measure. Each case
returns 2,079 selected rows, 1,916 defined measures and a sum of 1,895,765.

## What changed

A footer may carry explicit Compact Protocol field tags, including tags
that arrive out of field-number order. A field number here identifies a
property of a metadata struct. It is separate from a Parquet column ID.
The fast path walks the original footer without allocating. An explicit
tag triggers a bounded rewrite in private memory. The existing parser
then sees increasing field numbers. Binary values and list order are
preserved. See the [memory map](../../../engine/MEMORY.md#compact-protocol-footer-order)
and [instruction audit](../../../tests/check_writer.py).

[Fixtures](../../../tests/metadata_order.py) start from PyArrow 26.0.1
and DuckDB 2.0.1 files with 6,789 rows, NULLs, multiple row groups and
Snappy. The Arrow file uses page V2 with checksums. A test-only rewriter
changes just the footer and its length. Variants cover schema elements,
column chunks, column metadata, row groups, combined changes including
statistics, all-explicit reversed order and all-explicit ascending order.
These are controlled wire-format variants of two writers. Their defaults
already worked. PyArrow and DuckDB each read back every value. The
[engine tests](../../../tests/writer.py) check each row ID with its measure,
mixed files in both orders, repeated shards and grouping under all three
schedules. They also require failure with empty output for malformed
metadata and an incompatible unselected column.

The [full run](validation.log) passed 3,075 table cases, 168 query
cases, nine SQL cases and 399 floating-point checks. Of 612 damage probes,
342 were rejected and 270 remained readable, all within expected outcomes.
The [Apache snapshot](apache.tsv) still has six exact matches in 110 files.
All 23 malformed files were rejected. The snapshot tests a
narrow integer query. Many files lack a usable integer column or need
other unsupported features. There is no claim of general writer support
or safe handling of arbitrary inputs.

## Performance

[Warm medians](tables.md) · [100-shard reports](reports.csv) · [Count controls](views.csv) · [Matched layouts](metadata.csv) · [Every group](reports-full.csv)

On the original 100 million ClickBench rows, Q37 took 114.22 ms vs
107.02 ms for DuckDB and Q38 took 65.70 ms vs 62.62 ms. All 298,787 URL
groups and 42,155 Title groups agreed. Across these reports and four count
controls the median paired ratio of v30 to v31 ranged from 0.98 to 1.02.
That is too small to draw a strong performance conclusion from this run.

The [matched inputs](../../writer_data.py) have two million rows in eight
shards per layout with 8,192-row groups. The normal and reordered cases
select the same 1,347,376 rows. Arrow took 13.18 and 13.00 ms respectively
in the reader. DuckDB took 15.82 and 25.41 ms. For DuckDB-written files
the reader took 10.84 and 11.37 ms, and DuckDB took 15.36 and 21.92 ms.
The reordered layouts also carry more tag bytes. These are short runs,
and they do not isolate the cost of individual parser operations.

Run `bash benchmarks/writers_decode.sh` from the project root with the
[local prerequisites](../decode/README.md). The harness rotates fresh
reader processes and resident DuckDB 2.0.1, excludes one warmup, checks
every output and keeps seven rounds per case. Measurements use the
Linux ARM64 Docker guest on Apple Silicon. The two preliminary preflight
files record an earlier development build and are excluded from the tables.
