# Streaming SQL and external grouped counts

[Quick start](../../../README.md#stream-a-file-list) · [SQL dialect](../README.md) · [Layout](../../MEMORY.md#streaming-sql) · [Results](../../../benchmarks/results/stream/README.md) · [Reproduce](../../../benchmarks/stream/README.md)

The opt-in reader handles one statement over a **caller-pinned sequence of
local Parquet files**. It keeps one live path, one scan and one aggregate
state. It can return more groups than fit in its in-memory table. The
[ordinary SQL reader and REPL](../adaptive/README.md) now share the run
writer and merge routines for selected grouped counts and aggregate
joins. Their input, budget and replay contracts are separate.

For a prepared R2 snapshot use [the separate remote input protocol](../../../benchmarks/remote_stream/README.md).
It shares these aggregation and spill routines. It replaces the counted
list with a sequence of acknowledged files and a checked closing count.
This lets a reader start before the index knows how many files will match.

## Use it

From the repository root after [setup](../../../README.md#recreate-the-local-tools),
use [the two-file list](../../../examples/orders.paths) or send a list on
standard input.

```sh
./zeroduck --files-from examples/orders.paths --groups-in-memory 8192 --stats \
  -q 'SELECT customer_id,count(*) n FROM t GROUP BY 1 ORDER BY n DESC,1 LIMIT 5'

printf '2\nexamples/orders-a.parquet\nexamples/orders-b.parquet\n' |
  ./zeroduck --files-from - --scratch-mib 0 \
    -q 'SELECT count(*),sum(amount),min(amount),max(amount) FROM t'
# 100000,-4678,-100,100
```

- Use `FROM t`. Choose scalar expressions from `COUNT(*)`,
  `COUNT(m)`, `SUM(m)`, `MIN(m)`, `MAX(m)` over one supported integer
  measure, or one signed integer key followed by `COUNT(*)` with
  `GROUP BY`. Ordinary supported filters may use other columns.
  Numeric sums use the existing signed 128-bit accumulator. An empty
  selection has count zero and NULL sum, min and max. A grouped query
  emits zero rows in that case.
- Use `ORDER BY 2 DESC,1` for a reproducible ranking with ascending
  signed keys and NULL last on a tie. The count alias also works.
  An optional SQL `LIMIT` is 1 through 131,072. Without a limit the
  reader can emit all groups. Without `ORDER BY` this implementation
  emits key order followed by NULL. SQL makes no ordering guarantee
  in that case.
- Joins, DISTINCT, grouping by bytes or multiple columns, grouped sums,
  input paths in SQL and GitHub aliases are outside this mode. It runs
  serially. It does not consult the experimental index or choose an
  Iceberg snapshot. Keep every path and its contents stable through exit.

### List contract

The first LF-terminated line is a positive decimal count up to 2⁶³−1.
Then supply exactly that many nonempty LF-terminated path lines. Each
line is at most 4,095 bytes before LF, with no NUL or CR. Spaces are
literal. There is no quoting, glob expansion, trimming or deduplication.
**Repeated paths contribute once per occurrence.** EOF after the final
newline is mandatory. Close the pipe even if you already sent the
declared count. A missing line, extra bytes, unreadable file or incompatible
selected column fails the query. File count is independent of shell
argument space. Individual Parquet, SQL and numeric bounds still apply.

For a list on disk use paths relative to the directory containing the
list. For `-` use paths relative to the current working directory.
On native Linux ARM64, absolute paths refer to that machine. On other
hosts only container-visible paths work. The launcher exposes the whole
input directory read-only as `/data` inside a disposable Linux ARM64
container. Use a dedicated folder readable by UID 65534 and relative
paths beneath it. Treat both the list and the files as trusted. No
sandbox or snapshot validation is provided by the list format.

The launcher uses a cached Apple Container image on macOS if available
and otherwise tries Docker. Set `ZERODUCK_STREAM_RUNTIME=apple` or
`docker` to select one on non-native hosts. Both use
`rust:1.90-slim-bookworm` with networking disabled for the reader.
The image may need to be pulled before launch.

### Limits and reporting

The launcher selects `zeroduck-stream-wide`. Its [48 MiB SQL layout](../native/arena.csv)
allows 128 KiB of SQL including NUL. The same positive integer list
implementation as the native CLI switches to exact membership lookup
above 16 non-NULL entries. Direct and counted inputs share
[plan tests](../../../tests/sql/plan_cases.py) with 10,000 output expressions,
60,000 integer alternatives and quoted strings. The original
`zeroduck-stream` is a control for earlier measurements and proofs.
The earlier remote frame and scatter paths have their own contracts.

| Option | Default | Meaning |
|---|---:|---|
| `--groups-in-memory G` | 131,072 | 1–131,072 live non-NULL keys. A separate NULL counter requires no slot. This is a key budget, separate from process or page-cache memory. |
| `--scratch-mib M` | 256 | Integer 0–8,796,093,022,207. Bounds the sum of both temporary file lengths in MiB. Zero rejects the first overflow. Filesystem allocation and metadata can cost more. |
| `--scratch-dir DIR` | `/tmp` | Existing writable Linux directory with `O_TMPFILE` support. On desktop the default is inside the container. A host bind mount may lack that operation or write permission. |
| `--stats` | off | Append one eight-integer CSV record to stderr after the answer. No scratch file is opened if every key fits. |

The grouped example above writes the following counters in order.

```text
2,12,4,3122032,4684320,4684320,97561,8192
```

| Field | Meaning |
|---|---|
| 1 | File occurrences consumed |
| 2 | Initial key runs written, including the last flush after a spill |
| 3 | Total merge passes over key runs and any subsequent ranking runs |
| 4 | Peak combined logical scratch bytes |
| 5, 6 | Scratch bytes read and written, including run headers. These count application I/O, independent of caching and device traffic. |
| 7 | Exact groups before LIMIT, including NULL |
| 8 | Peak non-NULL keys in the table |

Fields 2–8 are zero for scalar results. The native interface accepts
`.build/zeroduck-stream --sql "$sql" G M DIR [1]` with the counted list
on fd 0. The optional final 1 enables stats. Native paths are relative
to the process working directory. The [wrapper](launch.sh) opens the
list and sets that directory. All parsing, scanning, spilling, merging
and CSV rendering run inside the packed ELF.

## Why a local top ten can lose the global winner

On the 49-file SF1 sample, the winning part appeared 57 times and never
entered a file's top ten. Summing just the local winners lost **all ten**
of the global winners. See the [diagnostic](../../../benchmarks/results/tpch/EXECUTION.md).

1. [Bind once](manifest.hex). Read the count and path records in 64 KiB
   blocks. Use the first footer to bind SQL. Release that mapping and
   reopen the first file for the actual scan. Advance the count only
   after the scan, close and mapping release succeed. Feed one reused
   path slot to the existing reader. Check exact EOF before finishing.
2. [Accumulate](groups.hex). Probe a half-full or sparser table by the
   full signed key. An existing key increments its count even at capacity.
   Only the next new key forces a flush. Sort the occupied slots by
   signed key with the existing stable radix routine. Copy the partial
   counts out and clear occupied slots. Resume with that same new key.
   Keep the NULL total in a separate slot throughout.
3. [Merge by key](merge.hex). A run contains an eight-byte body length
   followed by little-endian pairs of signed 64-bit key and positive
   unsigned 64-bit count. Merge up to eight sorted runs at a time,
   adding equal keys with carry checks. Each generation has at most
   `ceil(previous runs / 8)` runs. No in-memory directory grows with
   the number of runs. No spill pass scans the Parquet data again.
4. [Rank final counts](finish.hex). Once each non-NULL key occurs exactly
   once, reuse the table as an array of final pairs. Sort bounded windows
   by count descending, preserving key order on ties. A key below rank
   K in its window already has K distinct final keys ahead of it
   globally. Only **now** can the reader keep just K from each window.
   Merge those runs with the same ordering. With no LIMIT keep them all.
5. [Render](output.hex). Insert the NULL group before the first strictly
   smaller count or at the end. Apply the final limit and stream CSV in
   a 64 KiB buffer. The in-memory path uses the same ordering and renderer.

[Scratch I/O](scratch.hex) uses two unnamed mode-0600 files, alternating
input and output. Bound both live lengths before each extension. Seal
the output with `fdatasync` before truncating the previous generation.
Positive short transfers advance by the actual byte count. Retry
interrupted list, scratch and output transfers. Reject failed transfers,
short scratch EOF, impossible lengths and grouped count overflow.
Linux releases the temporary files on final descriptor close, including
process death. No persistent runs or recovery journal are left behind.

**Use the process exit status as the commit signal.** The reader waits
for all inputs and all required merges before returning rows. Input or
budget failures return status 2 without a partial answer. A failure while
streaming the final CSV, a failed stats write or cancellation can leave
output bytes in a pipe. Discard any output on nonzero exit and retry the
whole immutable list. There is no automatic retry of a partially
processed file or checkpoint resume. A pipe producer must pin the
intended list and guarantee its declared contents are complete.
