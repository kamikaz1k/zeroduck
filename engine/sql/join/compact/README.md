# Sharing routines between Parquet scans

Both layouts start with the same [buffered source](../source.sh).
They keep the original single-table scan and SQL frontend in place. A
join can call a helper in that scan when its arguments, return register,
scratch space and continuation agree. For instance, the join and ordinary
Zstandard decoder have identical instructions and literal tables, but
the code between decoder regions includes a required-page check specific
to the join. Moving that check would change which error handler runs.

| Build flag | Source after `--buffered` | Packed size |
|---|---|---:|
| `--buffered` | Original layout | 82,576 B |
| `--decoder` | [decoder.hex](decoder.hex) shares five Zstandard regions | 78,404 B |
| `--shared` | [common.hex](common.hex) and [shared.hex](shared.hex) also share metadata readers, formatting, Snappy dispatch and literal tables | 74,204 B |
| `--text` | Shared plus the [Zstandard copy](zstd.hex) and [text offsets](offsets.hex) | 74,204 B |

Text changes 147 words in the single-table code, including 91 slots that
previously held alignment padding. Both callers use the same Zstandard
loop. A distance of at least 16 and at least 15 spare output bytes allow
the last vector to extend past the match. The cursor is restored to the
exact match end. Remaining matches use a bounded eight-byte or scalar
copy. The [guard tests](../../../../tests/sql/text_copy.py) include
overlapping history and mutations of the eligibility checks.

On eligible two-field text grouping pages, the reader translates
dictionary pointers into four-byte offsets as it gathers values. A zero
marks a rejected row. A PLAIN page can use the same representation
after interning its strings. This avoids a separate pass over eight-byte
pointers. The [page tests](../../../../tests/sql/text_offsets.py) also
exercise numeric, nullable and mixed-page exits. The [layout audit](../../../../tests/sql/text_layout.py)
compares the entire image against Shared and checks all changed transfers.
See the [measurements](../../../../benchmarks/results/analytics/strings.md).

Each file lists **original** word positions. The first word of `h` is at
file byte 0, `r` at 176, `s` at 48,816, `j` at 57,008 and `k` at 61,104.
An `omit` line selects single words or half-open ranges. Other lines
supply complete little-endian instruction or data words with matching
source indices on the right. During development, offline analysis
compared reachable paths and calculated branch distances. The
[copy step](copy.awk) only removes or substitutes complete words in
source order. It does no instruction encoding or branch arithmetic.
The offsets in
[kernel_offsets.py](../../../../tests/sql/kernel_offsets.py) are used
only by tests and verification.

There is a maintenance cost. Relative to Buffered, Decoder changes one
planner transfer and 226 retained kernel words. Shared changes four
planner transfers and 891 retained kernel words. Both update two length
fields in the header. When the original source changes, recheck the
displacements and literal destinations before updating a pinned digest.

### One concrete call

In Buffered the instruction at `k1366` calls the join codec dispatcher
at file byte 66,080. In Shared it calls the existing scan dispatcher at
byte 5,152. Both dispatchers save the link register at the same offset
on the caller's stack, then select the decoder for that page. When a
page uses Zstandard, execution reaches the decoder at byte 12,880.
The join resumes just after its own call. The page buffers still belong
to the worker that called it.

The two instructions at `k4840` that propagate a carry provide a
different example. They remain in the join kernel and move from byte
80,464 to 72,304. Their bytes are unchanged. The proof harness checks
the same arithmetic claim at the new offset.

Run `bash tests/sql/layout.sh --stages` before using a changed image.
The [structural test](../../../../tests/sql/compact_layout.py) independently
compares transfers and literals against the buffered executable. It also
checks that size savings are fully accounted for. See the
[memory map](../../../MEMORY.md#sharing-code-between-the-two-scans) for
the calling assumptions and
[measurements](../../../../benchmarks/results/sql-compact/README.md)
for the correctness and timing controls.
