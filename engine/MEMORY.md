# Zstandard decoder memory map

Each decoder invocation saves its registers in a 208-byte frame, then
reserves 262144 bytes on that worker's stack. All ranges below are in
bytes from the **new** stack pointer, with the end excluded. The save
frame is [262144, 262352). The stack grows down. File mappings, decoded
Parquet pages and shared worker results live outside this area.

| Start | End | What lives here |
|---:|---:|---|
| 0 | 112 | Repeat offsets, lengths, table state and saved cursors |
| 512 | 1536 | Normalized frequencies and scratch, including run padding |
| 4096 | 6148 | Literal-length FSE table |
| 8192 | 10244 | Offset FSE table |
| 12288 | 14340 | Match-length FSE table |
| 65536 | 67588 | FSE table for compressed Huffman weights |
| 86016 | 86272 | Up to 256 one-byte weights |
| 98304 | 102400 | Up to 2048 two-byte Huffman entries |
| 131072 | 262144 | Raw decoded literals for Huffman or RLE, up to 128 KiB |

Gaps are reserved space. Each FSE region allows a four-byte header
and up to 512 four-byte entries. RLE and Huffman use the same literal
region in mutually exclusive paths. Uncompressed literals can instead
point directly into the input. The table regions are disjoint even
when the decoder is working on a different phase of the block.

[The machine-readable map](zstd-map.csv) lists instruction ordinals
after the 120-byte ELF header and destination registers. Run
`tests/layout.sh` from the project root. The [checker](../tests/check_layout.py)
disassembles the packed image without modifying it. It compares all
listed base instructions, direct SP accesses in decoder code, frame sizes,
minimum capacities, selected size checks and error branches. It checks
overlap using the observed addresses before comparing expected addresses.
The archived v6 decoder must fail on the literal/Huffman intersection.
Its literal writes could also reach two weight regions.

When changing the decoder, review the instruction ranges, embedded data
exclusions, base sites, access sizes and bounds together. This is a
structural regression test. It cannot prove the safety of every computed
index, validate arbitrary control flow or check unrelated engine buffers.

## SQL executable

The single-table SQL study packs [reader.hex](sql/reader.hex)
followed by [frontend.hex](sql/frontend.hex). The current [SQL command](sql/README.md)
also includes the [join extension](#sql-join-extension). The Linux AArch64 ELF
has a 176-byte header, one RX load and an explicit RW stack. Reader word
zero starts at byte 176. SQL word zero is the entry at byte 48,816.
The SQL part contains 2,048 words, including constant slots 64–255 and
1816–1823. [The build test](../tests/sql/layout.py) checks both source
parts against the packed bytes, the v47 digest, the exact set of branch
changes, the five alignment words, the direct branch targets and the
frontend syscall sites. The v47 executable retains its original header.

The frontend reserves an anonymous, zero-filled 2 MiB mapping. The
[machine-readable map](sql/memory.csv) uses byte offsets with exclusive
ends. The static test derives the bases and critical limits from the
instructions and checks the eight regions for overlap.

| Range | Contents |
|---|---|
| 0–256 | Files, first schema, aggregate and grouping descriptors, and plan state |
| 256–288 | Up to 32 projection selectors |
| 512–608 | Pointers and lengths for six numeric CSV fields |
| 4096–135168 | Up to 8,191 16-byte tokens plus a zero sentinel |
| 139264–286720 | At most 128 KiB of statement bytes and one terminator per token |
| 327680–393216 | Up to 2,048 four-word predicate records |
| 524288–1048576 | Literal values, comparison pairs, copied names and output modes |
| 1048576–1081344 | One projected row, at most 32 fields of at most 1,024 bytes each |

The first schema pass reserves 0x810 bytes on the initial stack.
A zero at frame offset 0x800 distinguishes that pass from the later
bootstrap with a positive argument count. The context pointer is at
0x808. The binder copies names and literals before unmapping the first
file. It constructs a 16-byte-aligned argument vector for the existing
reader. Paths retain their original pointers and order. For `f` files
and `n` physical predicates, the allocation is
`16 * floor((f + 4*n + 17) / 2)` bytes. The context remains live through
output. The parent emits results only after checking worker completion.

The SQL worker launcher copies the full 2,048-byte frame described
below. A single primary term ends at 0x290. Up to 16 terms can occupy
[0x280, 0x380). SQL words 2001–2007 check the endpoint relative to the
first possible end. Words 1984–1987 transport its distance from the
parent frame end into the private copy. The stored endpoint references
the child's array, including when two terms preserve NULLs. The worker
does not need the parent's SQL context to decode a page. All the earlier
exclusions on live scratch and incompatible plans remain in force.

For compound scalar integer DISTINCT, words 2008–2046 validate the
term span and fold every term on a **defined** value before insertion.
The original input is read-only. X17 holds the end of physical values.
X12 equals one on entry to reader 6536 so the insert returns without
consuming another value. The earlier single-comparison partition path
remains available. The separate grouped page shortcuts at 1972–1983
and 1988–2000 can drop a neutral second term only on an all-defined
page. They leave the original terms intact for later pages.

These layout checks, the [local proofs](../verification/README.md#sql-frontend-and-workers)
and the [worker traces](../tests/sql/check_plans.py) cover different
properties. They do not make arbitrary files safe.

### Direct aggregate fallback

The [adaptive reader](sql/adaptive/README.md) appends 736 words at
byte 74,672 for grouping and 400 at 77,616 for joins. The
[layout audit](../tests/sql/adaptive_layout.py) checks the 79,216-byte
image, transfers across the old code boundary, literal pools, system
calls, spill frames and disjoint buffers. This map applies to direct SQL
and the prompt. Offsets in the following streaming section describe a
different executable.

| Region | Use |
|---|---|
| Plan [0x618, 0x650) | Ranking flag, grouped mode address, scratch controller, byte quota, join retry controller, window width and remaining attempts |
| Local table [0, 16 MiB) | 262,144 slots of 64 bytes. Occupancy is limited to 131,072 non-NULL keys |
| Single-table sort relative to the local base | Pointer arrays begin at 17 MiB and 17 MiB + 0x110000. Each can hold 131,073 pointers. Bins at 17 MiB + 0x220000 need 2,048 bytes below 20 MiB |
| Join sort relative to the local base | Two 1 MiB arrays at 17 and 18 MiB. Eight passes sort only the non-NULL keys. After the final swap, a NULL pointer at index 131,072 can use the first word of the retired second array. Bins start at 19 MiB |
| Join scanner [SP + 984, SP + 992) | Set before scanning. Zero selects the build, a positive plan address selects facts and a negated window address selects a retry build |
| Private spill control, 1 MiB | Allocated on first flush. Eight buffered inputs, one output and pending merge state. A run uses 16-byte key/count records or 64-byte aggregate records. NULL stays separate |
| Build scratch [4 MiB, 8 MiB) | Before probing, the duplicate path can count distinct attributes in 262,144 temporary 16-byte slots |
| Join retry, 12 MiB shared | One writer at a time. Space for a 64-byte header, 131,073 pointers and as many 64-byte records after a reserved first MiB |
| Join retry, 24 MiB private | Parent union and sorting space. Workers keep their ordinary mappings. Read a published batch only after a clean wait |

The failed worker path discards its partial state before serial replay.
The parent can consume an oversized union in successive runs without
reopening inputs. The 240-byte grouped spill frame saves the suspended
probe. Join children start with private state and publish to the same
bounded area. Since the parent waits before admitting another child,
memory does not grow with the number of windows. Total reads can grow.

### Direct exact distinct and byte-key spill

The [external reader](sql/external/README.md) adds 1,460 words after
byte 79,216. The [static check](../tests/sql/external_layout.py) binds
the 85,056-byte image to its source, cross-region branches and literal
references. The added [256 MiB layout](sql/external/memory.csv) is private
and allocated only on the external path. It is separate from the original
decoder state and the first attempt. The plan at offsets 0x650 to 0x66f
records the kind, final mode, control pointer and optional run length.
SP + 0x3e0 through 0x3ff belong to the external control, reducer marker
and parent mapping state during this scan.

At most 1,048,576 complete records occupy 64 MiB. Two 8 MiB pointer
banks index the same records. Fixed-width radix passes reuse the record
area for two banks of 32-byte records. Each first-pass signed key writes
8 bytes, a signed key and signed distinct measure write 17 including NULL
flags. Ranking and variable-width entries keep a 32-byte header plus the
label. Their maximum is 1 MiB plus 32. Each cursor has enough space to
refill one full record. A 16 MiB pool fits 8–256 cursors and each merge
retains just one independently pinned pending member. The FIFO for
cross-column labels borrows one of the scratch files before merging.
Both file extents count simultaneously against the local disk budget.

### Standalone local SQL arguments

The [native entry](sql/native/cli.hex) starts at byte 85,056. It reserves
112 stack bytes for six pointers and a 64-byte buffer. Three numbers of up
to 20 significant digits, two separators and the terminator take at most
63 bytes. The SQL core enforces the smaller value limits. For F file
arguments the entry reserves another `align16(8 * (F + 7))` bytes for
argc, the program name, four bound arguments, F file pointers and a null
pointer. The cap of 65,535 files keeps this extra frame at or below
524,336 bytes. The original strings stay in place. The core's existing
stack requirements and OS argument limits still apply.

The [ELF check](../tests/sql/native_layout.py) checks the pinned core,
each replacement instruction, the handoff and the new branches. The [argument tests](../tests/sql/test_native_argv.py)
protect the input frame and check stack alignment and pointer order.

### Native partitioned distinct and SQL storage

The [48 MiB frontend map](sql/native/arena.csv) applies to
`bin/zeroduck` and the counted-file reader. Token and flag slots each
cover a full 128 KiB input including its final NUL. Join filters use
separate buffers, then append validated 16-byte terms to a side-specific
vector for long or mixed filters. Pure long integer lists allocate a
signed set with twice the next power of two entries, up to 131,072
eight-byte slots plus a 16-byte header. The SQL area and the per-list
maps are separate. Mappings live in the query process.

The [spill control](sql/native/overflow.hex) starts at 2,048 bytes in
the first result slot. It stores the anonymous file descriptor plus one,
quota, tail, pair fallback and 64 chains at control offset 256, each a
16-byte end and payload charge. A link adds 16 bytes to the file charge.
Producers claiming a pair page reserve 4,096 payload bytes. Their page
and metadata buffers lie in the previously unused 4–8 MiB range of the
pair mapping. Readers start after the producer barrier and follow links
with a decreasing remaining-byte bound. Each reducer uses offsets
33–49 MiB of its own workspace for up to 8 MiB resident and 8 MiB
appended. The private set and cache remain below that staging window.
[Guard tests](../tests/sql/test_incremental.py) inject partial I/O,
short writes and contention. The [local proofs](../verification/native_proofs.py)
cover arithmetic under explicit preconditions.

The [ZQA1 layout checks](../tests/sql/analytics_layout.py) cover a
separate 20 MiB binder and 162 MiB executor. Three field vectors travel
in 4,096-entry pages when the compact plan cannot represent them.
An output uses at most 32,768 fixed 64-byte slots. Long label bytes
travel in separate records. The 16 MiB cursor area can hold 256 ordinary
64 KiB buffers or eight 2 MiB records. The scan frame and decoded vectors
retain their shared 73 MiB bound. See the [analytical contract](sql/analytics/README.md#planning-capacity).

### Streaming SQL

The [separate one-shot reader](sql/stream/README.md) appends 800 words
at byte 57,008 and applies [25 literal changes](sql/stream/hooks.hex)
to the single-table image including both ELF lengths. Its 4 MiB SQL
mapping retains the first 2 MiB above. The gap [0x600, 0x628) holds
the probe mask, key budget, multiplier, ORDER flag and stats flag. A
single reused path pointer enters the binder. Its stack allocation
therefore uses `f = 1` regardless of the file count. The cold hash flush
saves another 240 bytes of registers in aligned pairs before calling
the sort and scratch routines.

The [stream layout](sql/stream/memory.csv) uses three bases. All ends
are exclusive. `plan` is the SQL mapping above. `control` starts 2 MiB
into that mapping. `group` starts at the serial worker scratch base
plus 544 MiB. The existing worker mapping reserves 656 MiB of *virtual*
space. Page residency depends on the input and which paths execute.

| Base | Byte range | Live state |
|---|---|---|
| control | 0–0x400 | Counters, eight 64-byte cursors, integer formatting area |
| control | 0x1000–0x12000 | One 4 KiB path with terminator and a 64 KiB list block |
| control | 0x20000–0x30000 | 4,096 output pairs per scratch write |
| control | 0x30000–0xb0000 | Eight independent 64 KiB run input blocks |
| control | 0xb0000–0xc0000 | CSV output block with 48 bytes reserved before the next row |
| group | 0–4 MiB | 16-byte hash slots, reused for dense pairs after the last key merge |
| group | 16 MiB–16 MiB + 16 | NULL key and count, outside every spill run |
| group | 17–19 MiB | Two arrays of at most 131,072 eight-byte pointers |
| group | 19 MiB–19 MiB + 2 KiB | 256 radix counters |
| group | 48–112 MiB | Retained reader row offsets |

For G in 1–131,072 the hash has the next power of two at least 2G slots.
Empty slots have zero counts. Reserve pointer space only for live keys.
Flush by sorted pointers before inserting a new key past G. No pointer
survives the flush. Validate the previous scratch length plus the end of
the proposed write before each extension. No directory of files or runs
is held in memory. This bounds the additional state for file enumeration
and merging. Individual file mappings and the decoder retain their own
limits. Neither a key cap nor the file length quota limits total RSS.

The [layout test](../tests/sql/stream_layout.py) checks the packed binary,
incoming and outgoing jumps, register saves, syscall sites, critical
immediates and region boundaries including an overlap control. It binds
selected instruction proofs to the packed image. See the [I/O checks](../verification/README.md#streaming-query-execution).

### Remote index to streaming SQL

The [two extra images](sql/remote) are built from the streaming reader.
The 60,288-byte reader reuses the scan, aggregation and all spill buffers
above. After releasing each file it increments the 64-bit counter at
`control+0x38` and acknowledges that ordinal. It checks the closing count
and EOF before rendering any rows. The 62,192-byte planner is a separate
process. Its input window holds at most 16,384 records of 40 bytes and
its reply window starts at 1 MiB and holds at most 16,384 records of
24 bytes. The [layout test](../tests/sql/remote_layout.py) checks that
interleaving selection and range frames preserves the next allowed file
ordinal and cumulative transfer budgets.

| Host allocation | Bound per ZeroDuck query |
|---|---|
| Directory | Eight decoded pages by default, 256 KiB each. Up to 128 children per node and ten internal levels. Two monotone posting cursors and one current inventory leaf, plus one template leaf in the scale model. |
| Frame | Up to 64 file descriptions, 64 groups per file, 65,535 footer bytes per file. A posting leaf holds at most 8,192 fixed-size records. |
| Network | At most six outstanding leaf or range tasks by default, configurable up to 16. Compressed index pages are at most 257 KiB. Each Parquet range is at most 8 MiB. |
| Local storage | Two temporary files of at most 98,000,000 logical bytes each, with holes for skipped groups. Optional projection reuse adds at most 64 versions and a separate byte cap. It is off by default. |
| Result | 64 KiB receive buffer, incremental digest and at most 160 preview bytes. The CLI spools the answer to disk before exposing it to the caller. |

The host holds only one frame's descriptors and selected ranges. It
charges each request before queueing it, verifies the page or covered
extents and consumes responses in input order. Worker queues drain
between the inventory and data phases. The cross-file scheduler can
issue a later file's ranges while an earlier file is being scanned.
All files share the same worker limit. Six workers can hold at most
48 MiB of Parquet response payload, excluding transport copies. The
queue releases a response before admitting the next request. No
request crosses into the next planning frame. One transient file can be
fetching while the guest processes the previous one. Reuse needs a
matching acknowledgement. Paths and inodes are never recycled during
the query. An immutable cache hit still counts as another file occurrence.

These are object and payload bounds. Python object overhead, temporary
copies, the local Wrangler bridge, VM, filesystem caches and reserved
address space have separate costs. See [measured peaks](../benchmarks/results/remote_stream/README.md).
The compatibility publisher and the direct DuckDB staging control have
different limits. Neither runs inside the streaming ZeroDuck reader.

### Local scatter and gather

The [two local images](sql/scatter) use separate address spaces. Each keeps
the stream reader's 4 MiB plan and control mapping and 656 MiB private
scratch mapping, plus the current file. The partial image is 60,352 bytes. Its
scalar state occupies [control + 0x400, control + 0x430). Its grouped
state uses the 64 KiB CSV buffer for a 48-byte header followed by 16-byte
records. After the first flush each block holds 4,096 complete records.
The gather image is 60,736 bytes. It carries at most 16 bytes of a split
record at control + 0x400. Both uses end before the path at +0x1000.
The [static test](../tests/sql/scatter_layout.py) checks all new branches,
the two ELF extents, fixed changes and instruction receipt digests.

**Byte grouping is disabled.** The stream binder rejects byte keys at
PC 13585. Both local overlays leave the shared byte-arena pointer at
`SP+0x630` null. PC 5336 clears it, then PC 5338 branches unconditionally
to 5351. That skips the original 1,284 MiB anonymous shared reservation
and the store of its initial cursor. The older type guard at PC 6700 also
rejects an absent byte arena. Integer keys still use the existing private
hash table and spill buffers. The original stream image is unchanged.
Revisit both guards and the allocation before enabling byte keys.

The [ARM64 test](../benchmarks/scatter/test_wire.py) applies a per-process
virtual address limit before exec. A tiny grouped query succeeds at 768 MiB.
At 512 MiB both programs return status 2 with no output. A byte-key input
also fails cleanly with a generous limit. Account for the runtime, stack,
file mappings, temporary files and OS separately. Address reservations
are different from resident memory and cloud function settings.

### Dedicated worker pool

The [router](sql/exchange/README.md) is a separate 1,712-byte ARM64 ELF.
Bytes 0–175 contain its headers. The next 384 instructions fill one
read-execute segment. The 4,656-byte relational executable has the same
headers, 956 instructions and 656 bytes of inline grammar data starting
at byte 4,000. Both load at 0x400000 with entry 0x4000b0 and a
non-executable stack. The ordered 60,816-byte gatherer is an overlay of
the 60,736-byte gatherer above with entry 0x40beb0. The build checks
each executable hash, direct branches and the new image boundaries in
[route_layout.py](../tests/sql/route_layout.py) and
[relation_layout.py](../tests/sql/relation_layout.py).

Each map body can occupy 8 MiB per task. The coordinator holds up to
1,024 tasks at a time (default 256). On each side of a join, each
owner also keeps at most one sorted run per bit of a positive signed
64-bit task count. A request can describe up to 1,152 pieces, including
space for 128 run receipts across both sides. Each reader retains up to
32 MiB of compressed map pieces. An owner can also hold two generations
of runs during a barrier. By default a generation has a 24 MiB raw cap across
both sides, with up to 128 KiB extra for encoding on the wire. An owner returns up to 24 MiB of decoded
output and uses a separately checked spool up to 24 MiB across both join
sides. The coordinator limits its final merge input to 64 MiB including
the 64-byte header. A separate answer spool is capped at 64 MiB. See
[the protocol limits](../benchmarks/platforms/route_wire.py). The Linux
trials charged tmpfs pages to each container's 256 MiB memory limit.
These ceilings are independent. A worker can exhaust its container
before reaching a particular file limit. A failed stage produces no
accepted answer.

The optional [disk path](sql/exchange/README.md#using-a-private-disk-for-a-large-number-of-keys)
uses the separate 3,776-byte `external` ELF. The 176-byte header is
followed by 900 ARM64 instructions. The image accepts a read-only file
of at most 512 MiB. Mode 12 uses 128 KiB of anonymous memory. The first
64 KiB buffers output. The second holds at most 1,152 one-based
16-byte cursor slots. Even the last cursor ends at 18,448 bytes within
this second region. An input starts with a 64-byte envelope followed by
eight bytes of length per run and the corresponding sorted bodies.
Style 0 emits 16-byte key/count records and a final 48-byte header.
The caller reserves the header at offset zero, installs it and hashes
the completed file. Styles 1 and 2 emit a scalar or ordered counts
directly. Join products can also leave the image in 64 KiB blocks.

For `--peer-disk-mib D` let S = floor(D / 6) MiB. Four shares cover
the previous generation, current input, replacement and reply. SQL
scratch has a separate 2S allowance. One data share holds at most
S − 256 KiB of raw data to allow for framing and compression overhead.
The result budget is separate, at most min(floor(D / 2), 512) MiB.
Retained runs live on disk and stay on the owner. Reader map pieces
still have the same 32 MiB limit. The streaming receiver uses 64 KiB
blocks. Temporary files count toward the Linux page cache. On large
writes [the spill adapter](../benchmarks/platforms/peer_spill.py)
requests writeback at 16 MiB intervals and advises the kernel to
release clean pages. This is backpressure. There is no durable commit
or recovery journal. These checks bound individual allocations and
temporary files. They cannot guarantee that a process fits a cgroup.

Most relation operations use a 64 KiB anonymous buffer. For join
ranking, modes 6 and 11 with style 2 map a separate writable buffer
the size of the input, bounded by the 64 MiB image interface. Each
product is one 16-byte record after a 48-byte header. PCs 927–933
check the whole next store against the allocation. The host limits
this body to the size of the left input and runs the ordinary gatherer
with the same spill budget. The SQL parser only accepts style zero.
[Two local proofs](../verification/relations.py) check the available
space and address arithmetic under the given entry bounds.

With W readers, the coordinator keeps at most 2W pending tasks and at
most W live readers plus one gatherer and one planner. Each task references
at most eight file occurrences. The file staging budget is divided by W.
Each reader and the gatherer have independent spill limits. The shared
directory frame and cache stay on the coordinator. Unaccepted partials can
consume up to 2W times the per-partial disk limit, independent of the
cumulative limit on accepted state. One final bounded output spool is
verified before client delivery. See [budgets and framing](../benchmarks/scatter/README.md).

### SQL join extension

The [build script](sql/join/source.sh) preserves the single-table reader at
bytes [176, 48816) and the SQL entry at 48816. It changes 15 frontend words,
adds a 4,096-byte [planner](sql/join/plan.hex) at byte 57008 and places the
5,016-word [join kernel](join-by.hex) at byte 61104. The kernel omits its
standalone header, changes 68 existing words and adds 352 at the end.
The [baseline](sql/join/source.sh) changes 67. Comparing the two packed
readers, the [buffered path](sql/join/buffered.hex) changes 23 planner
words and one kernel word. The first 57,008 bytes are identical.
The 82,576-byte executable retains one RX segment
and a non-executable stack. The [build test](../tests/sql/join_layout.py)
checks the exact changed positions, source blocks, branch destinations,
literal pools, syscall sites and both decoder layouts.

#### Sharing code between the two scans

The [compact layouts](sql/join/compact/) keep the entry, the complete
single-table code and constants, and all planner storage at their old
addresses. The header changes only the two segment lengths. The planner
changes at most four direct transfers into the join kernel. The decoder
build has 4,325 words after byte 61,104. The shared build has 3,275,
including the four-byte mode literal. Both retain one RX segment, an
NX stack and the original scratch limits.

The two scan paths have different stack frames and different continuations.
Only helpers that agree on register, stack and return conventions can
share code. For example, both codec entry points save the link register
at SP+240. The Zstandard path still saves 208 bytes and reserves its
private 256 KiB workspace on the calling worker's stack. No scratch space
is shared across workers. The join-only required-page check between
decoder fragments retains its own failure destination. Failures inside
the common decoder go through the reader's existing child cleanup and
exit with status 2.

The [structural test](../tests/sql/compact_layout.py) follows the old and
new control flows together from the four planner transfers. It follows
calls and their continuations, checks normalized direct jumps and both
conditional successors, and compares the exact constant pools reached
by ADR and literal loads. The [offset map](../tests/sql/kernel_offsets.py)
also binds the join proofs and emulator stops to their new locations.
Return-register conventions are assumed, and the checks do not establish
memory safety for arbitrary input. Source word numbers in the following
discussion refer to the buffered layout.

Only one plan runs per process. For joins the [15-region map](sql/join/memory.csv)
uses the same 2 MiB zero-filled mapping. It holds two distinct schema
contexts, one shared token array, separate filter buffers and a 64 KiB output area. The extra byte per token at token address + 0x110000 marks unquoted
identifiers so quoted join keywords remain names. The fact key's original
case in `USING` survives the second schema lookup in its own 128 KiB range.
The two key filters and the workspace used to format each individual term
can each hold 128 KiB of text plus eight extra bytes per token. No
single-table predicate array or string dictionary is live in a join.

The native argv carries an optional dimension in slot 4 and the ordered
fact files from slot 5. Only the first fact footer and the dimension
footer are opened during binding. A self-join takes the only fact file
twice. Both schema mappings are released before the build. For `f` fact
files (1–65,535), the planner reserves `16 * floor((f + 13) / 2)` stack
bytes for the count, ten fixed slots, file pointers and a NULL sentinel.
The first slot carries an optional attribute. The mode string shares the
start of the context, which stays live for projection and worker selection.
The 80-byte dimension vector and 1,024-byte kernel frame below it are
cleared before use. The [planner emulator](../tests/sql/check_join_plans.py)
checks this with a nonzero initial stack, including both size boundaries.

See the [compact hash](#aggregate-join) and [attribute reduction](#join-grouped-by-an-independent-attribute)
for the table layouts. SQL selects the scalar or grouped worker allocation
at kernel words 2968 and 4754. Scalar workers publish a record each.
Grouped workers publish one partial per output attribute. At word 1506 the
parent transfers a complete numeric CSV row to the SQL formatter. Seven
16-byte spans cover the optional key and the six aggregate fields. The
formatter may repeat or reorder up to 32 fields. The limit counter belongs
to the parent, after worker completion and sorting.

In the default reader, the parent records the number of retained bytes at
context + 2,040. The first output address is context + 1 MiB. A retained
prefix is shorter than 32,768 bytes and the next complete row takes at
most 32 × 1,024 bytes, including delimiters. Together they use at most
65,535 of the reserved 65,536 bytes. The formatter flushes at the
threshold, at the final row or LIMIT, and on a scalar result. A short
write follows the existing error path. The [layout test](../tests/sql/join_layout.py)
checks the actual bounds, cursor accesses and branch destinations.

The planner chooses shared row groups for 1–16 fact paths and whole files
for 17–65,535. This only changes work assignment. At k1251 the Snappy
decoder resumes in the existing single-table decoder after the length
varint. It checks the expected decoded length before reading the first tag.

#### Choosing a probe after dimension filtering

Kernel words 5016–5045 scan occupied build slots, recording signed
endpoints and checking for a common multiplicity. For a nonempty set of
`n` distinct keys, `max - min + 1 == n` proves there are no holes. A span
covering every signed 64-bit value wraps to zero and fails this check.
For any other span `s`, the [range code](sql/join/dense.hex) uses unsigned
`key - min < s` so either sign and intervals crossing zero need just one
bounds comparison. A complete scalar interval needs no lookup table.
The five 64-bit fields beginning at SQL context byte 288 hold the length,
first key, scalar weight, optional map address and group count. With
length zero, a zero first field selects the private per-key hash. A
nonzero first field holds the shared build address for the sparse probe.
The reader clears both fields before classifying the selected dimension.
For a simple dimension comparison the
[private hash path](sql/join/reduce.hex) also filters the fact key when it has no
predicate of its own. An inner equality requires both values to match.

For incomplete intervals the [span check](sql/join/bounded.hex) at
5340–5342 accepts lengths 1 through 131,072. A scalar build with common
weight revisits the occupied pointers at 5348–5359 and stores 1 only for
these keys in the zero-filled map at +8 MiB. Grouped builds store the
biased references below. Both probes reject out-of-range offsets before
loading and skip a zero reference before updating a worker slot. Even
the final four-byte load ends within the reserved 512 KiB. The parent
finishes this map before starting workers. Each process runs one query.

The [sparse probe](sql/join/compact/probe.hex) uses the same 4 MiB table
for larger spans, including the wrapped zero at the signed endpoints.
The parent changes the 8-byte payload of occupied slots **only after**
establishing equal positive multiplicities. For scalar queries it saves
the common weight at context +304 and normalizes each slot to 1.
For grouped queries the number of selected records must also equal
the distinct non-NULL key count. Otherwise the original table stays
intact for per-key reduction. On the unique path the weight in each
slot is 1, so the upper 32 bits are zero. The parent replaces the low
word with the group reference. Record offset `16*i + 1` becomes index
`4*i` after a 32-bit shift right by two. This drops the validity bit
in the high word. The store at `base + 8 + 4*index` ends at byte
`16*i + 11`, inside the original build slot. The parent finishes
before k1324 reuses the occupied list. No new mapping is needed.

With a zero span the map field at +312 distinguishes a compact result
from the old per-key worker path. It holds the build base for a scalar
or the build base plus eight for groups. Generic and defined-page probes
compare full keys, wrap at 4 MiB and read the inherited mappings without
writing to them. A miss emits a zero reference. Wide and bounded hits
use the same private group slots and the same checked reducer.

With a common weight the scalar probe writes only 0 or 1 as the reference
for each logical row. At words 5136–5170 the measure pass intersects
those bits with validity, accumulates in registers, then stores one worker
record per page. Claiming another file preserves the earlier counts and
extrema. The scalar reducer applies the common weight once.

For [grouped joins](sql/join/attribute.hex), words 5192–5259 additionally
require one dimension record per distinct non-NULL key. Only the build
process writes the following regions. Offsets are relative to its 48 MiB
workspace and all intervals exclude their upper bound.

| Region | Use |
|---|---|
| 0–4 MiB | 262,144 slots of 16 bytes. Key and multiplicity, or key and reference on the wide compact path. |
| 4–8 MiB | 262,144 slots for interning arbitrary signed attributes. NULL has a separate reference. |
| 8–8.5 MiB | Up to 131,072 four-byte references indexed by `key - min` |
| 17–18 MiB | Original list of occupied key pointers |
| From 20 MiB | Count, padding and the 16-byte dimension rows, compacted in place to one per distinct group |

The output cursor advances only on the first appearance of a group, so
it never overtakes the input cursor. Group `g` has a biased record offset
`16*g + 1` and a fact reference `64*g + 1`, leaving zero for a miss. Each
worker initializes at most 8 MiB of 64-byte slots once. The reducer uses the
same ordinal to recover each partial. The [layout audit](../tests/sql/join_layout.py),
[map model](../tests/sql/check_join_attributes.py) and [proofs](../verification/README.md#sql-inner-joins)
check complementary parts of that argument.

## Experimental signed index readers

The [local component tests](../benchmarks/tpch/README.md) use separate
executables. The [layout check](../benchmarks/tpch/layout.py) pins their
identities and checks direct branch targets and the common page walker.
The shipped SQL layout stays unchanged.

| Executable | Additional memory and limit |
|---|---|
| `ingest64` | A private 17 MiB mapping. At byte 0, up to 8 MiB of signed keys and 128 KiB of optional validity bits. Scratch starts at 8.25 MiB. The 65,536 four-byte counters start at 16.25 MiB. Reject more than 1,048,576 rows or 131,072 distinct non-NULL keys per frame. |
| `backfill64` | One trusted group per file. Reuse the existing sorted pointer array for the output vector. Each non-NULL value replaces at most one consumed pointer. |
| `tree-probe` | The shared lookup reserves a 36 KiB stack frame for one page at a time. A directory uses 32,832 bytes and a leaf 8,256. At most four directory levels before a leaf. |
| `tree-ids` | After returning from the walk, reserve 257 × 4 KiB on the stack for a 32-byte header and up to 131,072 ordered IDs. Read at most 8 KiB per body operation. Check the full list before returning it. |
| `tree-sql` | A 208-byte routing frame plus the shared walker. A single 64-bit mask selects at most 64 files. |
| `tree-local` | The same routing frame and walker. After the walk returns, reserve 20 KiB of stack. Bytes [0, 12,288) hold up to 8,224 bytes of checked map. Bytes [12,288, 20,480) hold a 32-byte header and are then reused for up to 8,192 bytes of IDs. |

The two SQL variants stage pointers at offset 0x1f0000 in the SQL mapping.
The 1,024-pointer window ends at 0x1f2000 exclusive, below 0x200000.
No input path is overwritten. Only after validation does the binder update
the context's pointer and count. A short read, a missing ID, a stale pin
or an unsupported width retains the complete input. The standalone probes
signal errors instead. All paths require a trusted external catalog.

[Bounded emulation](../verification/index_window.py) checks the final
selected path vector and forces a short read at each of eight points.
The [instruction proofs](../verification/index_wide.py) bound individual
operations under explicit assumptions. The checks do not prove the
correctness of an arbitrary file or the full query implementation.

## Scan frame and parallel ownership

The table CLI uses the first 1,024 bytes of its 2,048-byte frame for
the original scan state. Offset 384 points to a private
anonymous mapping of one byte per flat field plus one for ordinal zero.
Instruction 4591 checks the leaf count against the remaining footer length
before adding one. The descriptor packs optionality in bit zero and the
physical type above it. Both schema and chunk list lengths use the same
bounded compact varint reader. Tests cover crossings at 14, 127, 128 and
16,384 fields, including selecting the last field, and malformed counts.

The first file mapping stays live for its schema prefix. In parallel
mode the parent parses it before cloning, so children inherit the same
descriptors and name resolution. Subsequent scans compare the full prefix first. A mismatch invokes
the flat permutation check described below. The 4096-byte result slots no
longer contain schema copies. A late mismatch fails the whole query.

In v35, 9966–9982 ask Linux to suppress speculative read-around on the
file mapping before reading its magic and to prefetch the validated footer.
The former uses MADV_RANDOM and the latter POSIX_FADV_WILLNEED. At
9983–10008 each selected chunk of at least 4096 bytes gets the latter
hint in file-relative ranges of at most 4 MiB. The 64-byte temporary
save frame keeps SP aligned. SP+0x40 is the previous frame's mapping
base and SP+0x248 is its file descriptor. These calls do not change
the parser cursors, payload or file position. Unsupported advice can
hurt latency and has no effect on the query answer. No cache is dropped
by the reader.

In v42 the original eight bytes at SP+0x208 split into an unsigned
32-bit file descriptor and a 32-bit read-ahead state at +0x20c. The
64-bit stores at 1563 and 1619 reset both on a new input. All descriptor
loads for mmap, close and file advice use the low word. A file can begin
on a different filesystem than the preceding file, even on the same worker.

On the first selected chunk of at least 64 KiB, 11004–11032 allocate
a 128-byte Linux ARM64 stat buffer below the 64-byte save frame and
call fstat. The buffer ends before any saved register. The device major
occupies bits 8–19 of the low word. For nonzero majors or an unsuccessful
stat, state 1 keeps bounded file hints. X15 minus X2 reconstructs the
original file offset after using X1 as the syscall buffer. A zero major
selects state 2, requesting MADV_NORMAL once for the mapping. It then
skips further column hints. The metadata path still begins with MADV_RANDOM.
The major is a heuristic for virtual mounts. Some local filesystems
also use zero. A bad choice can affect I/O volume and speed. No hint
supplies a size, pointer or value used by the decoder. The two injected
errors and mixed files are covered by [static checks](../tests/check_device.py)
and [the runtime control](../benchmarks/vm/device_check.sh).

Worker zero's shared slot at offset 128 holds the queue cursor on a
separate 128-byte line from bytes 0–63, including the group-list pointer
at 56. Other workers' slots are 4096 bytes apart. Before clone the parent initializes the
file cursor past the first path assigned to each worker. Frame offset
400 initially stores the bootstrap file count, then zero or the shared
file cursor address. Offset 408 preserves argv during bootstrap. For one
file, frame offset 976 points to the shared ordinal instead. Each worker
compares its local ordinal at 392 against the shared counter and claims
a group with an exclusive load/store. All workers parse the metadata.
Only the owner decodes pages. The parent waits for every worker and
checks status before merging output.

For single-pass scalar DISTINCT, v34 introduced
`clone(CLONE_VM | SIGCHLD)` at 9725–9732. File descriptor tables stay
separate. Each worker receives a separate 2 MiB anonymous stack with a
64 KiB inaccessible lower guard and a copy of the 2,048-byte scan frame.
SP+0x270 is relocated to the worker's SP+0x290. Argument strings, paths
and the canonical schema are read-only after binding. Workers create
their own scratch, mapping, normalized footer and permutation buffers.
The stack and surviving worker mappings live until the query exits.
The guards at 9673–9695 and 10115–10118 exclude existing scratch,
permutation, footer and IN state, a predicate vector, paired or composite
groups, secondary or compound filters and a partition pass. v36 also
admits primary byte-key frequency counts. v37 allows either file or
row-group scheduling under the same isolation checks. Stack setup or
clone failure takes the ordinary process path. The result queue
always stays in its shared mapping.

v44 admits single-pass grouped pairs at 11033–11039. A secondary
predicate still goes through 10115–10118. The other exclusions at
10909–10920 and 9682–9695 still apply. Each worker keeps its own
allocator cursors. The coordinator starts the reducers only after
all producers, including any process-private fallbacks, have exited.

In v46 the first result slot at +672 also carries a launch decision.
The default is zero, which retains the original shared arena. A value
of one means the coordinator may replace it with a private anonymous
mapping visible to every process sharing the same address space.
Only the first eligible launch sets one. Instructions 11515–11532 and
11620–11623 require a single primary byte predicate, a nonzero matching
arena at SP+0x608 and SP+0x630, no partition pass and either zero or
that same pointer at SP+0x7c0. Any launch with separate address space
clears the decision before cloning. Worker failure still fails the query.

After the last launch the coordinator initializes a 1 GiB scalar or
1,284 MiB grouped arena and publishes the page-aligned base by an
exclusive release store only while the decision is pending. Workers
acquire the same decision before scanning. A worker waiting for the
coordinator can cancel after 64 checks with 20 μs sleeps. Cancellation
and publication compete on the same word. Cancellation, allocation
failure and mixed launches retain the original map for everyone.
SP+0x608, SP+0x630 and live aliases at SP+0x640 and SP+0x7c0 move
together. The old virtual mapping remains reserved until exit. No
worker needs to copy the records between maps.

For independent grouped counts, v40 adds 10903–10971. The stack
mapping grows by exactly the used predicate vector length. The 2 MiB
stack and lower guard are unchanged. The writable region above the
frame holds private copies of the archived 400-byte records. The final
fixed term end moves to the worker's [0x500, 0x600] and each archived
end moves to offsets 144 through 400 of its own record. The last
address of each range is a legal end pointer only. A live IN cache,
active vector cursor, earlier private scratch or unsupported mode keeps
the process-private path. Reordered fields and late footer normalization
continue to allocate per worker. A worker can retire while another
still uses the shared address space. Parent reduction waits for all
processes. See [the packed checks](../tests/check_sharing.py).

In v38, `+` selects the shared row-group cursor for fewer than eight
files. For eight or more, workers begin with the file queue. Each file
owner publishes spare row groups in its own 4096-byte result slot.
The following words are separate from the queue at +128, the second
measure at +264, the page pool at +384 and the page cursor at +512.

| Byte | Role during an active file scan |
|---|---|
| 640 | Number of unclaimed groups, descending from N−1 to zero |
| 648 | Address of the argv cell following this file occurrence |
| 656 | One group reserved for this worker, zero once consumed |
| 664 | Guarded stack pointer saved by the parent on a successful shared launch in v41 |
| 672 | Byte arena choice in the first result slot, zero, pending or aligned address |

At 10459–10469 and 10520–10524 the owner reserves the first group,
writes the argv position and release-publishes the remaining count.
The list parser at 315 decrements X29 before each group. Its previous
value identifies that group uniquely within this file. At 10470–10493
a worker consumes the reserved ordinal or checks both the descending
counter and the argv position before a successful exclusive decrement.
A worker missing a group still parses its metadata. Empty input lists
of groups publish zero. Repeating a path produces different argv cells.

Only when all files have been assigned may a worker visit a different
slot. At 10494–10519 it reads at most eight counters at stride 4096,
selects a nonzero one, then reserves one group before reopening the
file. Reading the position between LDAXR and STLXR ties the reservation
to the file that published it. A helper records that slot in SP+0x188,
which is otherwise unused during file scheduling. It never publishes
the same file again. Helpers can claim later groups on that visit.
An unconsumed reservation when the worker retires rejects the scan.
This assumes immutable files throughout the query. The explicit `^`
mode still walks every file using one global row-group cursor.
See [packed checks](../tests/check_balance.py) and
[uneven and repeated shards](../tests/balance.py).

For masked string frequency grouping, v33 adds a pool of available
workers at byte 384 of the first result slot. Each worker has a cursor at
offset 512 and a pointer to the pool at 520. A retiring worker contributes
one token. A busy owner can borrow up to three tokens when at least 1 MiB
of compressed data remains. Page helpers inherit the immutable selection
and reset their allocation cursors at SP+0x610 and SP+0x638. SP+0x7f8
is zero for an ordinary scan, the number of helpers for an owner, minus
one for a private helper and minus two for a shared-address-space helper. The
exclusive claim at 8875–8883 advances by the page's logical row count,
including NULLs. V2 pages remain with the owner. The owner waits and
checks each status before returning tokens. The error path drains
outstanding children before exiting with status 2.

At 10817–10879 a v40 helper can share address translations with its
owner. Each successful clone has a separate private 658 MiB mapping.
The first 2 MiB contain a 64 KiB inaccessible guard and a stack.
The copied frame includes the temporary 32 bytes of saved registers.
SP+0x10 and SP+0x240 are redirected to the following 656 MiB of
demand-paged scratch. The original mask and file remain live through
the wait. The owner records up to three bases in its own result slot
at bytes 768, 776 and 784, separate from the scheduler at 640–663.
10888–10902 clear these cells and unmap the ranges after the last
successful wait. A failed setup can use the original fork path with
the shared map. At 11601–11609 a published private arena rules out a
separate-address-space helper. Its owner continues scanning instead.

1228 clears the dictionary reference at SP+0x50 on each new chunk.
The active encoding at SP+0x40 may change on every page. 2328–2335
and 2390–2394 restore dictionary mode after intervening PLAIN pages
only if this chunk has a dictionary. On a deferred dictionary,
10880–10887 use the owner's bytes at +288 MiB. A helper saves the
owner's scratch base at its own SP+0x188, unused by a helper that
never returns to file scheduling. The helper writes resolved references
into its own +416 MiB region. The [page tests](../tests/mixed_pages.py)
move whole ID pages and preserve page headers, payloads and CRCs.

For eligible Snappy V1 pages the incoming mask is inspected in bounded
eight-byte blocks and a byte tail. A fully rejected page advances the
logical cursor without decompression. The header, sizes, Snappy length
prefix and declared CRC are still checked. This does **not** validate
the compressed commands or IDs inside skipped pages. A deferred byte
dictionary is identified by its negated end at 8967. The first selected
ID page restores the pointer and resolves it in separate dictionary
scratch. The input contract remains trusted, well-formed Parquet.

Grouped queries use a private 32-bit reference per logical row in scratch
starting 48 MiB above the group table. The private mapping now spans
656 MiB. The group base is at +544 MiB. At most 16,777,216 logical
rows consume the final 64 MiB at +592 MiB. This keeps references
disjoint from the dictionary at +416 MiB across multiple data pages. Zero means no match. Occupied slots
encode their byte offset plus one, including slot zero and the NULL slot
at 16 MiB. The filter saves the end position at scan-frame offset 416,
then advances the output cursor by four bytes per row or 32 per eight
absent keys. The measure pass biases its group-table base by minus one
and adds each nonzero reference after zero extension. Static checks cover
the stride, bias and cursor save/restore. See [measured memory and CPU
placement](../benchmarks/results/cache/README.md).

The four-stream Huffman loop at instruction 4068 shares the existing
table and literal areas. It checks compressed lengths and output bounds,
then refills only while every input has at least 64 bits and the shortest
output has at least five bytes left. A refill provides at least 57 useful
bits. Five codes consume at most 55. Short tails reuse the scalar decoder.
The build checker covers the new table reference at 4096. Scan-frame
ownership and cursor arithmetic still rely on review and runtime checks.

### V14 grouped reads

The all-present single-comparison loop masks the first index to 18 bits
and uses a 64-byte slot stride. A hit emits the slot byte offset plus one
as a 32-bit reference. Zero means rejected. Misses use the original checked
probe. The static gate checks the mask, stride, bias, store width, miss
branches and the separate zero store. Shared row-group mode reuses the
existing queue at byte 128 of the shared region. Each worker advances
its private row-group ordinal across the entire argument list.

### Aggregate join

The [join reader](join.hex) reuses the v14 image with redirects at entry,
new group insertion, worker publication and pre-sort output. The dimension scan uses a private
80-byte argument block and its own 1,024-byte reader frame. After the build,
the new stack pointer is the original entry pointer plus 32 bytes. The
new argument count excludes the four dimension arguments. The reserved
program-name slot stores the dimension hash base. The fact reader frame
is cleared before re-entry. The dimension mapping remains live until exit.

The build hash uses 262,144 16-byte slots (4 MiB). Each holds the signed
key and its unsigned multiplicity. NULL keeps its separate slot at +16 MiB
and never joins. A build collision advances by 16 bytes and wraps with a
22-bit mask. The scalar build skips measure arithmetic. It still advances
the uncompressed INT64 cursor by eight bytes per defined value and the
logical cursor by the row count. The grouped build consumes its attribute.

After build, the first occupied-list word at +17 MiB holds the distinct
non-NULL count. At 16,384 or more keys the parent uses the parsed fact
predicate to bound the number that can join. It treats the displaced first
pointer as one possible match and reads only entries 1 through count−1.
The remaining keys use the same signed comparison masks and left-to-right
AND/OR rules as fact filtering. The pass stops at 16,384 possible matches.
Otherwise the parent replaces the count word with the smaller upper bound.
This estimate affects only page preparation. Every fact is still filtered
and probed normally. Workers inherit the mapping read-only by convention.

For a bound of at least 16,384 the reader
requests Linux MADV_POPULATE_WRITE for the private 16 MiB fact hash before
probing. The range begins at scratch +544 MiB, excludes the NULL slot and
ends below the +592 MiB limit. An unsuccessful hint leaves the ordinary
demand-paged path usable. Eight workers can commit 128 MiB for hashes
when many keys pass the predicate but few occur in the facts. The threshold is a heuristic.

Each fact slot has 64 bytes. An occupied private slot proves that the
same build slot contains the same key. At a private hole the probe resumes
at the private byte offset divided by four in the dimension. It checks
the resolved private bucket again because holes can precede an existing
match. Multiplicity is cached at offset 56 for scalar joins. A hit in
the compact build maps to four times its byte offset in the private hash.
The 4 MiB build and 16 MiB probe wrap independently.

Each worker reduces its occupied list before publishing. It writes six
64-bit words (rows, low sum, defined count, high sum, minimum, maximum)
to its own 4 KiB slot. The scalar mapping reserves 32 KiB for eight workers.
The parent checks schema and worker status and combines those words with
carry checks on both counts. The worker's count multiplication
checks the upper product word and the cumulative addition checks carry.
With at most 2^64−1 joined rows, any sum of signed 64-bit measures fits
signed 128 bits. The low product, unsigned high product and high-limb
cross term implement that sum modulo 2^128. MIN and MAX need no weighting.

Run `benchmarks/join.sh` to verify the packed layout, the worker redirects,
the frame transition and the probe and overflow guards.

### Join grouped by an independent attribute

The grouped reader consumes the two additional argv slots before entering
the scalar join's frame layout. The dimension measure pass records the
biased group offset, a validity bit in bit 32 and the signed attribute.
Zero references and the NULL key slot are skipped. The record count is at
hash base + 20 MiB, followed by 16 bytes per selected non-NULL key row
starting 16 bytes after the count address. At most 1,048,576 records
fit the enforced bound. The last byte lies below the end of the 592 MiB
scratch reservation. Worker hashes stay private and the build hash stays
read-only during probing.

Each worker reserves a private 24 MiB output area. Each dimension record
indexes the private fact hash at four times (low 32 bits minus one).
An occupied fact slot contributes to the corresponding attribute bucket.
The worker publishes only those output buckets and a reserved NULL slot
in its existing 32 MiB shared slice. The parent merges attributes into a
fresh 24 MiB area and sorts once. Serial execution sorts its own area. Duplicate dimension rows retain
their individual contributions without emitting joined pairs. The NULL
attribute slot follows the 16 MiB main hash. Radix sorting and output use
the existing group list and the same 131,072-key ceiling. All capacity
checks occur before emitting the first row. See `tests/check_join_by.py`.


### String classification and short Snappy literals

The single-table reader compares byte slices in place. Instruction 2826
forms the end pointer after checking the four-byte length and payload.
At 4780 the operator selects the comparison. The new predicates reuse
the equality mask. A match writes zero and a miss writes one into the
existing eight-byte outcome array. Dictionary pages classify entries once
and PLAIN pages classify defined values. Definition levels handle NULLs
separately. Substring search retains the cursor immediately after the first
matched byte, so a failed suffix can retry an overlapping candidate.

At 1312 a Snappy literal of at most 16 bytes may use one vector load and
store when both compressed input and output have at least 16 bytes left.
Only the declared literal length advances the cursors. Any excess bytes
are outside the produced prefix and cannot be sources for backreferences.
The decoder still requires exact output length. Short boundaries use the
original checked loop. No string-specific scratch or new stack frame is
needed. See [static checks](../tests/check_strings.py).

### Long Snappy literals and matches

Instructions 1277–1282 check the entire literal against both spans before
1313 sends lengths above 16 to 1656. Copy 16 bytes and repeat only while
more than 16 remain. Advance both cursors by the final 1–16 bytes, then
load and store the last 16 bytes ending at those cursors (1324–1326).
The first iteration guarantees this range begins within the literal.
Only bytes already copied can be written twice.

Backreferences pass offset and output checks at 1296–1302. The path at
773 also requires offset >= 16 and length > 16 at 4544–4548. The next
16 source bytes are therefore available before each load. The store must
precede the next load because a later source can include the just-produced
bytes. The final load at 781 ends at or before the last completed store's
end, even at distance 16. It shares only the tail store and exit with
the literal loop. Smaller offsets retain their forward-copy path. The
reader uses existing instruction slots and unchanged scratch space.

### Interior Snappy commands for byte arrays

The v32 loop uses no additional stack or heap space. The header at
8778–8783 checks the claimed length against the page size before loading
the current column type from SP+0xc0. X3 is dead after reading the length
varint. Zero selects the previous numeric decoder. For BYTE_ARRAY, X3
initially holds one and then the nonzero address of the immutable 256-byte
length table at 8714–8777. The original copy paths preserve X3 and return
to the page selector at 1252.

In v34, instructions 8677–8682 require at least 129 compressed bytes
including the tag and 128 free output bytes for two commands. Shorter
spans enter the original end check at 8712.
An unsigned byte indexes the table. Zero hands extended literals and
four-byte copies to 1257 with the tag consumed and both cursors otherwise
unchanged. For short literals, up to 60 bytes follow. For one- or two-byte
copies the maximum output is 64 bytes. Input advance comes directly from
the tag. The speculative 16-bit read always stays within the input guard.

In v34, before using a backreference, 8698–8701 and 9752–9755 require distance
between 16 and the produced prefix length. Other distances go through the
original validator, including zero and short overlaps. Each command issues
four ordered 16-byte loads and stores. The preceding store supplies any
bytes needed for the next dependent load. Only the logical length advances
the output pointer. The first command consumes at most 61 input bytes.
Even the second literal's tag and full 64-byte load fit in the guard.
See the [original tag table](../tests/check_interior.py) and the
[paired window audit](../tests/check_vectors.py).

In v35 the interior loop also covers dictionary-encoded pages. Each
command moves two pairs of 16-byte vectors. v37 uses independent
16-byte loads and paired stores for those same 64 bytes at 8703–8708
and 9757–9762. A backreference must cover
the entire logical length in the already produced prefix. Speculative
bytes after that length cannot become logical output. A short overlapping
copy goes to the original validator. At 9770–9811 a numeric PLAIN page
can instead decode a literal of up to 16 bytes and one copy of up to
16 bytes. The combined guard needs 34 input and 32 output bytes. A
failure to select the second tag resumes decoding at that tag. The
[instruction checks](../tests/check_commands.py) validate both guards
and the test writer exercises legal and illegal copy offsets.

In v38 the numeric pair at 9771–9811 checks for at least 18 input and
16 output bytes, and accepts at most eight logical bytes per command.
It derives the next tag address from the initial address plus two plus
the tag shifted right by two. A speculative two-byte distance load
after that tag stays within the guard. On a failed copy check, X0 is
still just past the second tag for the original decoder at 1257.
Any short overlapping backreference takes that decoder as well.

For `contains`, v46 filters batches of 32 or 16 legal starting positions
at 11841–11933. The first test compares the first and last literal
bytes. The first mismatch during exact verification supplies a new
offset and literal byte for later comparisons. This avoids repeatedly
testing uninformative endpoints on some inputs. D23 starts at zero
on a new classifier page. A vector load must end within the current
string for both offsets. The short and single-byte paths remain.
Every candidate still passes the exact suffix check, which retries
one byte after a mismatch. See [the packed checks](../tests/check_span_mix.py).

At 9812–9887 standalone byte COUNT(*) can avoid materializing all
classifier results on all-present PLAIN pages. Empty equality and
inequality inspect the length and check the complete span. Substring
matching uses X1 zero as a return selector. The ordinary path has a
nonzero reference destination. Both paths check exact payload consumption.

### Byte page bounds

Version 39 adds a V1 Snappy PLAIN shortcut for standalone COUNT(*) on
BYTE_ARRAY. No mapping grows. During footer preflight 10574–10611
check FileMetaData field 7, a list of TYPE_ORDER unions. The list must
cover every leaf. A normalized explicit-field footer clears the proof.
10612–10628 recognize a raw byte leaf or a UTF8 converted type for the
primary column. The reader continues to assume a consistent schema and
truthful [column orders](https://github.com/apache/parquet-format/blob/master/src/main/thrift/parquet.thrift#L1365-L1381)
and [statistics](https://github.com/apache/parquet-format/blob/master/src/main/thrift/parquet.thrift#L247-L294).
Each worker owns the following registers.

| Register | Lifetime and content |
|---|---|
| D31 | One footer, number of type-ordered leaves or zero |
| D27 | Primary leaf binding, byte-order eligibility |
| D30 | One V1 page, cursor just before the nested statistics or STOP |
| D29 | One predicate test, initial letter of the operator |
| D28 | One page test, logical rows minus the checked null count |

2344 saves the cursor before both generic header skippers. Existing
checksum and compressed-span checks run before 10634. 1355 also rejects
a negative ZigZag uncompressed length. The ordinary mask and decoder
path at 8784 handles grouped, distinct, independent, non-PLAIN and
unsupported cases. 10680–10723 save X0 and X1 in a temporary 16-byte
stack pair. X16 holds the stored page end while X6 bounds every
metadata load by the payload start. The checked null count must be in
[0, page rows]. Even empty PLAIN strings require a four-byte length.
Only the recognized V1 tail with max_value and min_value qualifies.
The optional exactness flags must both be true if present. Other
layouts take the original decoder.

10724 checks min ≤ max using unsigned bytes. 10754 compares a bounded
value with a NUL-terminated argument, including when the value itself
contains zero bytes. For prefix matching, consuming the argument
counts as equality. The sorted endpoints give a set of possible
relations. LT and GT together can hide an interior match and always
fall back. Otherwise all relations must either satisfy the predicate
or all fail. A match adds the number of defined rows. The logical
cursor advances by **all** rows. The fast exit checks the Snappy
length prefix and rejoins the existing page increment at 8818.
Skipped bodies are not validated beyond the stored CRC when present
and the prefix. A file with false, internally consistent statistics
can produce incorrect results.

### Independent columns

The table reader reserves 2,048 bytes below the kernel's initial SP.
Existing scan state and the numeric reverse CSV buffer stay below 0x400. The
reader copies the primary argument pointers into the former argv slots.
The path cursor still points into the original argument vector. The
new frame is private to each worker.

| SP range, upper end excluded | Use |
|---|---|
| 0x400–0x438 | Adjusted argc, secondary byte literal, primary argv and path base |
| 0x438–0x460 | Boolean operator, group and secondary names and ordinals |
| 0x460–0x480 | Active pass, saved hash base, secondary terms end and extra role flag |
| 0x480–0x4c0 | Group chunk descriptor |
| 0x4c0–0x500 | Secondary predicate chunk descriptor |
| 0x500–0x600 | Up to 16 secondary cutoff and relation-mask pairs |
| 0x600–0x640 | Count and order flags, shared arena base, value start and worker allocation state |
| 0x640–0x660 | Scalar distinct base, pair set base, private pair cursor and end |
| 0x660–0x670 | Measure scale and guard for one-time cutoff scaling |
| 0x670–0x680 | Primary and secondary IN lookup state |
| 0x680–0x6a0 | Partition result page, partition mask, ordinal and wait status |
| 0x6a0–0x6b8 | Second measure option, scale and active measure flag |
| 0x6b8–0x6c8 | Secondary predicate fractional widths, one byte per comparison |
| 0x6c8–0x6f0 | Alternate sum low, defined count, sum high, minimum and maximum |
| 0x6f0–0x700 | Primary predicate fractional widths, one byte per comparison |
| 0x700–0x740 | Independent second measure chunk, or two saved mode pointers in partitioned grouped distinct |
| 0x740–0x748 | Second measure ordinal |
| 0x748–0x750 | Page CRC plus one, or zero for absent |
| 0x750–0x760 | Canonical leaf start and optional permutation allocation |
| 0x760–0x770 | Active ordinal mapping and physical progress |
| 0x770–0x780 | Saved incoming schema cursor and end |
| 0x780–0x788 | Physical type of the active column before decoder normalization |
| 0x788–0x790 | Composite frequency mode, zero in other queries |
| 0x790–0x7a8 | Extra predicate vector base, end and active record |
| 0x7a8–0x7b8 | Any archived OR, current schema match |
| 0x7b8–0x7c0 | DECIMAL scale during binding, saved X8 during byte decoding |
| 0x7c0–0x7c8 | Shared masked frequency arena |
| 0x7c8–0x7d8 | Saved final connector and IN cache while earlier clauses run |
| 0x7d8–0x7e0 | Active final byte predicate fused with grouped count |
| 0x7e0–0x7f0 | Reusable private normalized footer base and capacity |
| 0x7f0–0x7f8 | Original on-disk footer boundary for page reads |
| 0x7f8–0x800 | Saved X8 during footer re-encoding, helper state during eligible data scans |

At process entry argc is at SP+0x800 and the first user argument at SP+0x810.
The first 0x790 bytes retain the v28 offsets. The stack stays 16-byte aligned.
The worker entry after binding uses the saved argument pointers.

With `--also`, the engine evaluates the filter stages
once. An empty selection bypasses both measure passes. Otherwise 6734–6770
exchanges the scalar state, physical ordinal and decimal scale and starts
the second chunk at 1222. Its mask cursor starts at the same logical row.
For scalar results the second count persists across files while the primary count uses the
existing file reduction. Each worker writes its alternate result in
[0x108,0x130) of its own 4096-byte slot, clear of the queue at 0x80.
After all children succeed, the parent reduces slots at +256 then +0.
The single COUNT(*) comes from the primary reduction. Backwards formatting
emits the additional fields first. The conservative 373-byte output bound
fits in [0x270,0x400) after the scan. Live state at 0x268 and below survives.

Grouped pairs require an explicit key. The private table and parent
merge each reserve 48 MiB. A companion slot is 24 MiB past its primary
64-byte slot, including the separate NULL key at +16 MiB. A second
measure pass biases the base at 7300 and reuses the same 32-bit group
references. The compact shared lists begin at +2 MiB and +14 MiB in
each 32 MiB worker slice. Each holds at most 131,073 records of 64 bytes.
Only the primary slot supplies the key and row count. At 7338 the parent
merges both records before advancing to the next key. At 7360 output
loads both sets of fields before formatting. A third measure would need
new space for both hash slots and worker records.

A scale of -1 selects binary64 arithmetic. DOUBLE uses the eight-byte
decoder. At 7630–7655 FLOAT uses the four-byte integer decoder and
widens each raw low word in place with FCVT. X24 counts defined physical
values. The writable decoded area at +32 to +160 MiB holds at most
2^24 eight-byte values. The sum and its error term occupy
the two integer sum words. Instructions 6976–6987 compute the TwoSum
residual and accumulate it separately, dropping a NaN correction after
non-finite arithmetic. Worker reduction adds both words of every partial
sum. MIN uses FMINNM and MAX uses FMAX. Empty states are excluded before
merging extrema. Formatting at 7100 temporarily reserves 832 bytes below
SP. Multiplication by powers of two or five expands the significand into
at most 768 decimal digits. Keeping the first 18 significant digits gives
a round trip to binary64. The printer restores SP before returning.

Floating-point filters bind each column independently at 7682–7783.
The two fixed sets of up to 16 cutoffs occupy [0x280,0x380) and [0x500,0x600). Extra sets live in the vector below.
A width of 19 marks a special literal. Fractional literals permit 18
places with an absolute coefficient up to 2^53. The division is binary64.
FLOAT cutoffs narrow to binary32 and widen again before comparison.

For general comparisons, 7656–7681 writes signed sortable words in the
decoded area. Before redirecting an uncompressed mapped DOUBLE stream,
the reader preserves the next physical address at SP+0x60. Both signed
zeros map to zero, NaNs to INT64_MAX, and other negative values invert
the low 63 bits. The source mapping remains read-only.

At 7876–7941 a single primary comparison with a non-NaN cutoff can
instead use FCMP. MI and LS both fail on unordered input so a NaN
value ranks above the cutoff. Fully defined pages can write selection
bytes directly. When the only scalar measure is the filter column and
there is no other predicate, the loop can consume the compact stream
directly, bypassing mask materialization and a second decode. NULLs
cannot pass this comparison. NULL tests and NaN cutoffs use the general
path.

The optional page CRC at 7376 is a signed Compact Protocol i32 decoded
as an unsigned bit pattern. The extra sentinel bit distinguishes zero
from absence. At 7426 the stored length is bounded by the remaining
chunk before CRC32X consumes whole words and CRC32B consumes the tail.
V2 includes the uncompressed levels. Empty payloads have CRC zero.

For a different schema prefix, instructions 7448–7567 compare root
counts and allocate 48 × (fields + 1) bytes on demand per process.
Each ordinal costs eight bytes of hash heads, 32 bytes of canonical
records and eight bytes for the permutation. Hash matches require equal
length and equal bytes. Consuming an ordinal zeros its availability word.
The chunk loop uses canonical ordinals for column roles and restores
physical progress before testing its end. An identical prefix clears the
active mapping, even after a reordered shard.

The scalar extended loop tests selection before loading a physical value.
At 6880 and 7608, at least eight logical rows must remain before the word load at
the current mask position. A zero word skips eight rows. Required values
advance 64 bytes. For optional pages, summing the eight validity bytes
gives the number of compact values to skip. Every input byte is zero or
one, so the partial sums fit in a byte. A mixed word or short tail advances
one row. Grouped and compact aggregation retain their own loops.

### Predicate chains

The primary clause and final prefix retain their fixed slots. On a second
prefix, 8056–8095 allocate a private anonymous mapping of 128 bytes per
remaining argument. Each additional prefix consumes four arguments and
archives one 400-byte record. The minimum argument check at 5030 includes
the current prefix. Thus each archived record has at least 512 bytes of
allocation budget. The reader appends records at a stride of 400. Short
queries allocate nothing here. Worker writes are private after clone.

| Record offsets | Contents |
|---|---|
| 0–23 | Name, operation and byte literal pointers |
| 24–55 | Canonical ordinal, Boolean connector, term end and private IN cache pointer |
| 56–79 | Sixteen fractional widths and eight padding bytes |
| 80–143 | Row-group chunk descriptor |
| 144–399 | Up to sixteen 16-byte cutoff and relation pairs |

8096–8213 bind every occurrence, check missing or ambiguous names, validate
types, align scales and resolve chunk paths after schema permutation.
Stage 0 evaluates the primary clause. Stage 2 iterates archived prefixes
in argument order and then the fixed final prefix. It resets the selection
count to the group start before each pass and updates the one-byte row
mask in place. Only pure conjunctions can bypass all remaining clauses
on an empty mask. A final AND can also skip its own pass on empty input.
Stage 1 reads the group key, then measures consume four-byte group
references. Each pass has its own page boundaries. Every exit restores
the hash base before continuing to the next group.

[Packed checks](../tests/check_predicates.py) pin the frame, vector stride,
end pointers, worker state, statistics checks and masked frequency paths.
The parser's individual term limit and the kernel's argv size still apply.

### Shared byte grouping

Explicit `--by` reserves 1,284 MiB of anonymous shared virtual memory at
5336 before fork. Workers see the same pointers after input files are
unmapped. Integer grouping leaves most pages untouched.

| Range | Use |
|---|---|
| Bytes 0–39 | Next free offset, byte marker, fused count flag, dummy NULL record and zero count |
| Byte 40 to 4 MiB | Worker count and reservation directory during ranking. Later reused for reverse CSV output, up to 2 MiB of hex plus prefix and aggregate fields |
| 4–132 MiB | 33,554,432 aligned four-byte tagged slots |
| 132–1024 MiB | Key records, including padding and abandoned reservations |
| 1024–1152 and 1152–1280 MiB | Two arrays of 16,777,216 ranking pointers each |
| 1280–1284 MiB | Radix counters |

Each record stores a pointer to its length at +0, an aligned 64-bit
count at +8, a four-byte length at +16 and the payload at +20. Stride
is `(max(length,12) + 27) & ~7`. The 20-byte header and payload fit,
including at 12 and 13 bytes where the stride switches from 32 to 40.
The allocator at 8445–8454, parent walk at 8455–8459 and partition
copy at 8460–8464 apply the same rule. The copy checks its end
before touching the destination. The minimum record size of 32 bytes
bounds the count at 29,229,056, below slot capacity. A separate limit
applies to full sorting. Keys are capped at 1 MiB. Hashing, comparison
and copying consume eight bytes only when
available, then handle the tail bytewise. Equality checks length and every
byte. The acquire load at 5407 pairs with release publication at 5448–5451.
The pointer to the length field has a nonzero eight-byte-aligned offset
from the shared base, strictly below 1 GiB. The slot stores
`(offset << 2) | ((length XOR (hash >> 22)) & 31)` in v46. Bits
5–31 recover all 27 significant offset bits. Five hash bits above
the 22-bit primary index combine with length for a quick rejection
at 5409, including on uniformly sized inputs. A tag hit
checks the complete length at 8989, then the exact bytes. Even an empty
string has a nonzero slot. Scalar byte DISTINCT uses the same layout.

A worker uses private cursor SP+0x638 and end SP+0x610 during insertion.
A refill claims the stride plus 96 KiB with an exclusive update bounded
at 5661–5664. Each remaining tail has at least 64 bytes and carries a
zero-count padding record with length equal to remaining bytes minus 20.
This synthetic length is at least 44 and the tail size is a multiple of
eight, so advancing from a padding record lands exactly on the next
reservation boundary.
Lost publication races also leave zero-count records. The parent can
walk all reservations by stride after workers exit. Exhaustion returns
status 2 even for small LIMIT values.

In v38, 10527–10560 batch up to 16 validated keys on the fused PLAIN
path only. Each entry stores the address of the payload and its low
22 hash bits. The 256-byte buffer starts at scratch +32 MiB, where
the ordinary path would materialize references. The input remains
in its mapping or in decompressed scratch at +160 MiB. D24–D26 retain
the base, input cursor and batch end. Prefetching a slot has no bearing
on equality or ownership. All accepted keys still pass through 6157
and the ordinary acquire and publication protocol. The final batch is
consumed before releasing the page. Keys of length 8 through 15 compare
two potentially overlapping words at offsets zero and length minus
eight, after checking the full length. These cover the complete key.

v45 extends batching to primary byte-key references, including dictionary
entries. 11465–11514 use 16 triples of (payload pointer, low 22 hash bits,
destination pointer) at worker scratch +589 MiB. This area fits between
the private 16 KiB counter cache at +588 MiB and the reference stream at
+592 MiB. A page owns its entries until the queue drains. D24 holds the
base, D25 the end and D26 the read cursor. D24 is zero for partition
passes and other ineligible scans. The older fused PLAIN consumer
selects its own 256-byte queue with X1 zero and has a separate return.
Neither queue changes the hash, probe order or publication protocol.

In v46 both queues keep the full hash in the same eight-byte word.
Only prefetch addresses use the masked value in X5. At 6157–6162 the
reader forms the tag in X10, masks the primary index and sets the
switch position. X0 and X9 preserve the payload address and length
through insertion, retries and overflow. All successful probes restore
the end pointer in X10 at 5452. Tags never prove equality. See
[the register audit](../tests/check_fingerprint.py).

The ordinary path advances through the destinations with placeholders,
including zero for rejected values. Full batches drain in input order.
11491–11514 drain any partial tail after the existing page-end check.
No consumer can read a placeholder until the routine has returned.
For fully defined keys, 11440–11452 check four resolved pointers within
the remaining span and write four zero offsets together only when all
four were rejected. A nonzero pointer or short tail goes back to 6098.
Nullable pages continue using definition levels.

For one byte predicate on the group key and COUNT(*), SP+0x608 selects
a single decode. SP+0x618 holds the value start. Rejected values produce
zero references. The loop at 5540 skips absent and rejected values and
increments the shared count at 5548–5551. After the barrier the parent
skips zero counts and maintains a descending list for LIMIT 1–64.
Larger limits and unlimited output use radix ordering. Before each
append, including NULL, instructions 11824–11829 reject a 16,777,217th
pointer. Such results fail before output even when every key fits.
Explicit LIMIT is capped at 131,072. Ordinary named-measure groups retain worker-local aggregation
and the 131,072 non-NULL group limit plus a separate NULL group.

#### Parallel ranking in v46

Only after production does the coordinator consider eight read-only
rankers for K ≤ 64, eight producers and a cursor at or beyond 196 MiB.
The first 132 MiB are reserved. This cutoff corresponds to 64 MiB of
reservations including padding. At 11624–11629 the producer writes each
reservation start as a four-byte offset in [128 KiB, 192 KiB), indexed
by that offset shifted right by 16. Reservations exceed 64 KiB, giving
each producer an exclusive cell. Dividing the cursor range into eighths
and rounding cuts forward to recorded boundaries prevents split records.
The final cut is the arena end cursor. Empty ranges are valid.

Each ranker uses one 4 KiB slice of the first ranking array, beginning
at 1 GiB + 4 KiB. It keeps at most 64 pointers and a count, with no
calls or stack writes. The parent retains the first 4 KiB. It waits for
all launched children and merges their lists through the ordinary
comparison, presence adjustment and NULL handling. Partial launch or
child failure falls back to the serial walk after reaping the children.
A failed wait fails the query. The directory is dead before output.
See [publication and rank checks](../tests/check_key_workers.py),
[failure controls](../tests/check_worker_controls.py) and
[record limits](../tests/check_compact_records.py).

At 8297–8333 a byte-key COUNT(*) with independent filters consumes one
mask byte per logical row and one reference per defined value. Selected
rows increment the shared count at reference minus eight. A selected NULL
uses the reserved counter at arena +32. The small-K path inserts that
record once after walking the arena. Larger K already appends it at 5311.
A final AND on the same byte key can combine classification and counting
at 8334–8371. Its NULLs cannot pass. A final OR retains the independent
group pass so earlier matches survive a rejected or absent key.

At 8390–8414 only all-present PLAIN data pages may use the mask while
reading lengths. Each validated physical value then has exactly one
logical mask byte. A rejected row emits a zero reference without hashing.
Nullable pages and dictionary pages take the original classification
path. Both entries preserve the live aggregate in X8 at SP+0x7b8 until
the value loop returns. Schema binding is complete before either entry.

[Packed checks](../tests/check_columns.py) and the [v33 audit](../tests/check_pages.py) verify instruction operands,
branch destinations and capacity inequalities. These checks do not
establish safety for untrusted files.


### Combining frequent byte keys

At 10009–10114 an all-present PLAIN page can consume its key directly
after validating the four-byte length and the whole value. This handles
nonempty keys for a primary frequency count or scalar DISTINCT and the
empty prefix for scalar DISTINCT. The latter must admit one empty string
when present. A zero in X1 marks the inlined consumer. Other paths have
a real reference destination. The routine reuses the private counter
array below for large grouped pages. Masks, secondary predicates, composite
keys and partitioned passes remain on their original paths.

At 10119–10157 strings of at least 16 bytes use two words for hashing
and 16-byte vectors for copying and full equality. The last partial
span overlaps a previous span instead of reading past the string.
Only an equal length and zero differences across every byte can accept
a key. See the [packed register and branch audit](../tests/check_intern.py).

In v46 bytes left after the word loop use the same 0x9e3779b1 multiplier
as the hash setup. Two- and three-byte keys use an exact extraction of
their bytes before mixing in the length. The third byte load at 11837
requires length three. Composite overflow groups mix the record address with
the same multiplier and rotate it by 23 before combining it with the
integer. Neither hash changes equality.

The ordinary frequency loop switches at 8,192 physical values. With
an independent selection mask, the threshold at 8417 is 8,192 logical
rows. Both paths use the otherwise unused group reference area at
+592 MiB for 8,192 private 16-byte (counter pointer, count) pairs.
Instructions 5719–5726 or 8419–8426 initialize exactly 128 KiB. Bits 5–17 of
the pointer select a slot. A full pointer comparison protects against
collisions. A conflicting update goes directly to the shared atomic
counter. Occupied entries flush once at page end. Smaller pages use
the direct loop. The scalar and grouped distinct paths bypass this cache.

The mask loop still consumes the validity stream before caching a count.
A rejected row or absent reference cannot enter the cache. A selected NULL
in an independent grouping pass uses its dedicated counter address. X5
retains the NULL policy until the final logical row. X4 is zero for direct
updates, otherwise it holds the private base. At 8443 the end cursor
moves to X5, and 5748–5756 flush the page using shared exclusive updates.
The worker does not transfer any per-key state to the parent.
[Packed validation](../tests/check_filtered.py) verifies the cache layout,
fallback branches and record size equations through the 1 MiB key bound.

### First probes and overflow

The first index uses the low 22 hash bits. Four consecutive occupied
slots with no equal key trigger a second probe sequence. This keeps
the first writes within about 16 MiB for bytes and 32 MiB for integers.
The same immutable key takes the same probe path in every worker.
There are no deletes. A lost publication race retries the current slot.

* Integers restart at 2^22 plus the low 25 hash bits. Including the last
  4,091 increments, all addressable slots end below 417 MiB in the map.
* For bytes, initial index i maps to 2^22 + 2i. After another four
  misses, 12065–12079 recover the original index and restart at
  2^25 − 1 − 5i. The first and second exclusive switch offsets are
  disjoint after subtracting 16 bytes. The second start is below
  3 × 2^22, and the third above it. From there the probe can reach
  every slot. See [the arithmetic audit](../tests/check_tiered.py).
  For grouped pairs the second run starts at 2^22 + 7i. Both
  indexes wrap at 25 bits and use SP+0x618 for their switch position.
  This word previously held the byte value start, already consumed
  before interning. The switch position clears after the final transition.
  Comparison occurs after increment and before wrapping, so the cleared
  zero cannot trigger another transition. The record bounds ensure
  an unoccupied slot exists.

### Exact distinct

Scalar `%` reserves one 1 GiB shared anonymous map. Only one of the
following layouts is live, chosen by the type of the filter column.

* Signed integers use eight-byte slots starting at 128 MiB. Zero
  has its own presence word at byte 64. Every other value occupies a
  full-width slot. The probe rejects after 4,096 unsuccessful probes. Atomic insertion increments the winning worker's
  scalar count. Summing these counts assigns each value to one worker.
* Bytes use 2^25 four-byte slots starting at 4 MiB and aligned records
  from 132 MiB to 1 GiB. The stride is `max(32, roundUp(length + 20, 8))`.
  Even the minimum stride limits reservations to fewer than 2^25.
  The presence word at +8 changes once on first physical use. Interning
  a dictionary entry alone never contributes to the answer. After the
  scan, scalar output uses stack storage because SP+0x610 may still hold
  a worker allocation limit.

For integer and byte dictionary pages, 9538–9639 record only observed IDs.
Width is 1–24 bits. The fast path requires at most 8,388,608 entries
and at most four entries per physical value. At +32 MiB in private
decoded scratch, one byte per ID marks use. The flag clearing loop
rounds up to a multiple of 32 within the first 8 MiB. At +40 MiB,
up to 64 MiB of signed gathered values go to the ordinary exact set.
Run and packed IDs are range checked before marking. Refill with a
32-bit word only when four bytes remain and fewer than 24 bits are live.
Unused final packed padding does not count as a reference. At 9640–9672
large sets can prefetch both banks eight values ahead. Paired probes
only skip occupied immutable entries. Insertion uses the original
exclusive retry on a potentially empty slot.

For runs of at least 128 packed values, 10388–10458 can check at most
256 one-byte observation flags once before processing a run. When every
dictionary entry has been observed, eight IDs at a time feed a vector
maximum. The maximum must still be below the dictionary size. Before
each eight-byte load both the remaining encoded span and the remaining
logical values must be at least eight. The final partial group goes back
to the scalar loop. Padding still cannot introduce an observation.

#### Deferred integer sets

For parallel scalar integer DISTINCT with all physical values eligible,
10158–10181 selects one insertion strategy for the entire scan. A worker
claims the choice at byte 128 of the set with an exclusive update.
A gathered dictionary batch with at least 64 observed IDs can defer
insertion. Other inputs need at least 256 values. The first 256 are
hashed into a private 256-byte sample on the stack. If fewer than half
the bins are occupied, the shared set handles the query immediately.
The sample and which batch wins the race affect cost only. All keys
are processed exactly. Explicit multi-pass queries bypass this choice.

The following offsets belong to the 1 GiB integer set, separate from the
worker queue and result slots.

| Offset | Use |
|---|---|
| 64 | Presence of zero in the ordinary shared set |
| 128, 136 | Insertion choice and shared fallback flag |
| 256 | Next partition for reducers |
| 4096–4607 | 64 atomic byte lengths |
| 128 MiB to below 417 MiB | Existing two-bank shared set |
| 448 MiB to below 961 MiB | 64 logs, each up to 8 MiB, spaced by 8 MiB + 128 bytes |

The two passes at 10182–10246 count bytes per partition, reserve a
contiguous run with an exclusive update, then distribute full eight-byte
values. The temporary frame costs 2,080 bytes. On a successful deferred
page, 10351 advances the cursor by eight bytes per physical value.
Uncompressed PLAIN INT64 needs this cursor for the next page check.

The parent first waits for every producer to succeed. It clears the
insertion flag at 10254. In v37–40 the second phase forked a fresh
process for every producer. That could fail with ENOMEM even if the
working set was small. In v41, instructions 10972–10975 record the
guarded stack in the original result slot at +664 only after a successful
shared-address launch. Private producers have a zero there. The saved
pointer is the start of a 2,048-byte frame and SP+0x240 points to the
worker's own 656 MiB scratch when it acquired any.

Only after the first complete wait may 10976–10992 launch a new process
on that stack with CLONE_VM. At most N−1 reducers launch. Each claims
whole partitions and adds to its own original slot. The parent takes the
next slot, also on a missing stack or failed clone. The coordinator
retains the producer count in X28. Children set X28 to zero. X20 tracks
successful reducer launches. At 10998–11003 the parent waits for precisely
that many children, then merges **all N** slots, including the original
counts of any producers without reducers. A failed child rejects the query
even if it already wrote its slot.

Each reducer can reuse the first 16 MiB of its retired producer's scratch
after all decoded input is dead. A missing scratch mapping obtains a new
16 MiB one. If this fails, 10995 goes directly to shared insertion for
each acquired partition. Construction never relies on stale bytes. The
active prefix is zeroed at 10307–10309. A partition holds at most 2^20 values. The
local set uses at most 2^21 full-width slots, a load factor of at most
one half, a separate zero flag and linear probing with wraparound.

If a log fills, its outstanding reservation fails without consuming bytes.
The producer inserts that entire batch into the shared set. All reducers
then replay retained values into the same set so duplication is harmless.
If a local probe reaches 128 slots, the reducer discards the provisional
count for that partition and retries the whole partition through the
shared set. Equal integers always select the same partition. The original
4,096-probe limit still applies to shared insertion. This is an in-memory
fallback and can cost more than scanning directly on very skewed inputs.
See [the packed audit](../tests/check_partitions.py),
[stack reuse checks](../tests/check_reuse.py), [forced failures](../benchmarks/vm/reducer_check.sh)
and [collision and capacity fixtures](../tests/partition_sets.py).

#### Byte dictionary counts

For a byte COUNT(*) without a secondary mask, 9888–9965 can reuse
the same checked ID parser. A dictionary of at most half the physical
page count takes at most 8,388,608 four-byte counters. They fit in
32 MiB starting at scratch +32 MiB. No ID can appear more than
2^24 times per page. X19 selects a one-byte presence flag (zero), a
same-key group (one) or a scalar count (two). A run contributes its
full count. Only logical packed IDs contribute. The final pass skips
unused entries and applies the filter decisions or atomically increments
group counts. A NULL-rejecting count still advances by the entire logical
page. The presence path keeps its separate gather area. See the
[packed scan audit](../tests/check_scans.py).

### Integer dictionary filtering and aggregation

At 9004–9391 the all-present low-cardinality path reuses decoded scratch
for either 256 eight-byte counts or a 256-byte decision table. Grouped
COUNT(*) on the filter key can add an entire RLE run to the appropriate
histogram bin. Scalar and secondary filters evaluate packed IDs in groups
of eight. Each ID is checked, including the vector maximum before leaving
the page. A failing page invalidates the entire query. Nullable or
unsupported pages use the general decoder.

At 9394–9488 an all-present integer measure can consume eight mask bytes
and eight signed values together. A zero mask word skips 64 value bytes.
The nonzero path masks off rejected lanes for the sum and preserves the
prior extrema for them. It accumulates unsigned low words and signed high
words separately. Even 2^24 unsigned low words sum to less than 2^56.
Addition with carry and the sign extension of the high half restore the
exact 128-bit result. Tails, nullable values and floats retain their
original handling. [Packed checks](../tests/check_vectors.py) cover the
stack, flag buffer, prefetch bounds and accumulator operations.

At 11765–11812 groups of eight packed 17–24-bit IDs occupy exactly
17–24 bytes. Four unaligned word loads, the last ending at the last
legal byte, extract two IDs each. The group must fit the validated run
and eight logical values must remain. Each lane is checked against the
dictionary size before the corresponding lookup. Short tails and
unconsumed padding take the original path. See the
[bounds for each width](../tests/check_key_workers.py).

For an all-present integer group key with one same-key predicate
and grouped DISTINCT, 11934–12064 can substitute an identity dictionary
when the page has at least twice as many rows as dictionary entries,
with 1 to 65,536 entries. The original dictionary stays at SP+0x50.
In archived v46, D27 marks this path for the page. Relative to the group base, [42 MiB,
42.5 MiB) holds the identity table and is clear of the partition cursors
at +44 MiB. The usual decoder validates physical IDs. The table is then
reused for 32-bit results by ID. Zero means unevaluated, bit 31 marks
rejection, and an accepted offset has a bias of one. Only observed IDs
create groups. The reference stream at +48 MiB still has one entry per
row, including zeroes for rejected rows. See the
[reference checks](../tests/check_span_mix.py).

There is a lifetime conflict in v46. D27 already holds the column's
eligibility for byte-order statistics across pages. In a mixed chunk the
ID stream can clear that flag before the next PLAIN page. This suppresses
valid skips and increases decoding work. The corrected path uses D29 at
11934, 11967 and 11982, after the predicate has finished with its temporary
at 10776–10807. D27 survives until the next column binding. See the
[register audit](../tests/check_page_order.py) and the
[mixed-page check](../benchmarks/vm/page_order_check.sh).

### Grouped distinct and composite keys

Grouped `#d` adds a separate 1 GiB map. The first word owns the allocation
cursor. The 2^25 aligned tagged slots at 4–260 MiB reference 32-byte
records in 260–1024 MiB. Workers claim 32 KiB blocks using an exclusive
update at 6001–6007 and initialize group, NULL flag and signed measure
before release publication. Bits 32–63 of the slot encode the nonzero
byte offset of a record, always below 1 GiB. Bits 0–31 hold the low
measure word. A mismatch at 5904 saves a record fetch. A tag hit still
requires an exact comparison of all three fields.
The capacity of 25,034,752 records stays below the slot count even with
lost races and unused block tails. There is no lock held by another
worker to wait for. Only the winning insertion increments cardinality.

Composite frequency mode (`#cK`, instructions 7784–7875) uses the same
pair arena for overflow. The four words hold the pointer to the byte key's length,
the integer NULL flag, the signed integer and the atomic count. A NULL
integer differs from zero. Every selected occurrence updates a published
record, including adjacent duplicates. Reservations lost to races and
unused block tails retain zero counts. After the worker barrier the
parent walks 32-byte records, moving the count to +8 and the NULL flag
to +24 only for ranking candidates. LIMIT 1–64 uses the existing small
ranking list. The output path loads no field beyond +24. The byte key
must be the sole predicate column. There is no second measure.

In v44 the first integer can occupy the byte record's first word.
The original length address is the unclaimed marker. Instructions
11245–11258 send NULL, that exact marker value and any different
second integer through the ordinary pair table. The claimant uses an
exclusive write. Once claimed, the value never changes. All workers
reconstruct the length address as record +16. String comparisons still
use the length and all payload bytes. The inline counter at +8 starts
at one in v44–46. In v47 each composite counter starts at zero and
holds the exact frequency. A group first appears only when its measure
is consumed, including when that measure is NULL. The page cache at
11289–11321 covers both counters and their overflow equivalents,
matching the exact counter address, using atomic increments on conflicts
and flushing and clearing up to 1024 entries at the end of each page.

After ranking shared pairs, 11259–11269 walk the byte records by stride
and keep only positive counts. The subtraction used in v44–46 would
discard every group with a count of one in v47. A pointer
within the first 1 GiB of the byte arena identifies an inline record.
11270–11288 turn only the final inline winners into ordinary 32-byte
records at +8192 in the pair arena. K ≤64 bounds this range to 2048
bytes. It is well below the first pair slot. The ordinary byte pointer
is restored in the copy. The input key and length stay intact.

#### Partitioned grouped distinct in v44

The 1 GiB pair table is still available for the serial path, partitioned
queries, skew and memory failures. Only parallel, single-pass `#d` tries
to reserve a second, anonymous shared 520 MiB mapping at 11334–11344.
If it fails, the normal path stays active. The primary header carries
the following fields, disjoint from the allocator at offset zero.

| Offset in bytes | Purpose |
|---|---|
| 128 | Producers can append to partitions. Cleared at the barrier. |
| 144, 152 | Canonical counts active through merge, and second mapping base |
| 256 | Queue index for the 64 reducers' tasks |
| 384, 392 | Distinct counters for a NULL integer group and integer zero |
| 4096–4607 | One eight-byte allocation length per partition |

The first 4 MiB of the second mapping hold 2^18 (key, count) slots,
16 bytes each. Zero marks a free key. NULL and zero use the dedicated
counters in the primary header. A nonzero group probes at most 2^18
slots, using an exclusive store and testing the complete key. Each
worker caches the counter address in its otherwise unused group field
at +56. After the second barrier 11058–11068 transfer the final count
once, clearing it after the transfer. An all-NULL measure group with
no cached address remains present with count zero. A fused byte group
uses the counter in the original interned record instead.

For an all-present distinct measure, v45 hoists the table pointer
and mode checks at 11407–11412. It still compares both the complete
group reference and the signed 64-bit value. After a zero reference
the loop may skip four more if at least five logical positions remain,
including the current one. The next 16 bytes must be zero. 11435–11438
then advance the measure cursor by 32 bytes, the reference cursor by
16 and the logical position by four. A nullable measure keeps the
original definition-level loop. 11453–11464 issue a write prefetch
only after bounding the next logged pair by the partition end and
masking its predicted slot to the local set size.
See the [v45 packed audit](../tests/check_batch_keys.py) and
[page boundary cases](../tests/batch_keys.py).

The v46 general measure loop applies the same four-reference skip at
11813–11823, conditional on a fully defined page and sufficient rows.
Missing measures always advance with the original definition levels.

At +8 MiB the mapping holds 64 partitions of 8 MiB each. At group
base +44 MiB each producer has 64 private cursor words, disjoint from
the reference stream at +48 MiB. The composite counter cache uses
16 KiB of this space in the mutually exclusive `#cK` path. Each
successful 4096-byte claim holds 256 pairs of (counter address, signed
measure). A zero address marks unused padding. Equal pairs always go
to the same partition. The producer takes the low six hash bits and
the reducer uses higher bits. No hash or tag can establish equality.

The old reducer barrier, stack guards and parent participation apply.
The 16 MiB local set has at least two slots per logged pair. A 64 KiB
private cache directly above the set combines up to 4096 counters.
Conflicts use atomic increments. The fallback scratch size is now
16 MiB plus 64 KiB, including for the scalar reducer. A full partition
or a missing scratch mapping replays that partition through the shared
set, including any producer overflow. A local chain of 128 occupied
slots sends just that pair through shared insertion. No slots are
removed, so a later occurrence follows the same path. Register X13
is zero for full replay and the nonzero local mask for single-pair
overflow. No second copy of a count is added at the barrier.

The [layout audit](../tests/check_grouped_pairs.py) checks the bounds,
control transfers, relocated IN index and nine injected conditions.
The [fanout checks](../benchmarks/vm/fanout_check.sh) cover a naturally
full partition, NULL-only groups, repeated paths and late damage.

The scalar loop at 5864–5881 reloads the physical value after the special
zero case and checks the remaining count before loading the next value.
Equal adjacent values have identical filter outcomes. At 1193 the grouped
measure loop clears D0 before each page. D0 and D1 cache a group address
and all 64 measure bits. The loop skips only a repeated selected pair.
Group addresses are stable during the page, including the NULL bucket.
No floating-point arithmetic is performed.

#### Group presence and offsets in v47

With one byte predicate on the byte group key, the first scan stores
32-bit record offsets and zero for excluded rows. The same 1,284 MiB
byte map applies. After interning, 12109–12121 read exactly four pointers
when at least four fully defined keys remain. A full-width comparison
with the arena base plus 16 masks each subtraction. The valid
differences are in [132 MiB, 1 GiB). Narrowing the four masked results
is exact. The scalar tail also handles definition levels. The independent
integer measure pages consume the offsets in row order. At 12080–12102
a composite page can skip four more values after an excluded one only
when the next four references are zero and five positions remain.
See the [composite loop audit](../tests/check_composite_stream.py).

For grouped distinct, a non-NULL measure contributes two for each new
pair. Shared insertion, private reduction and batched increments all
use the same units. At 12137–12151 a NULL measure for a selected byte
key can replace a zero counter with one. An exclusive retry rechecks
the counter, so it cannot overwrite a concurrent increment. The raw
counter for cardinality n is either 2n or 2n+1. Raw zero identifies an
unused record and raw one a selected group without a non-NULL measure.
This preserves ordering across distinct counts even when different
groups have different low bits. Only equal counts can change tie order.

After the producer and reducer barriers, the parent discards the low
bit at 6138. Integer grouping has its own presence tracking and keeps
ordinary units for nonpartitioned increments. At 12134–12136 the merge
normalizes canonical integer counters once, before clearing them. The
upper bound on records in the pair set and the number of partition
entries is far below the 63-bit limit. The [packed checks](../tests/check_null_marker.py)
exercise completion orders, NULL-only groups and shared replay.

### Partition ownership and output

The optional 2, 4 and 8 pass forms reserve a 4 KiB shared result page.
The parent clones one process at a time with the original argument
frame. That process uses the existing serial or parallel reader. Each
child has a new table and privately inherited ordinal. The integer and
byte paths at 6536 and 6548 use a deterministic hash to select one pass
before any insertion. Filters and full key equality still determine the
result. The byte rejection path restores the predicate pointer at 6560.
Input files must stay immutable across passes.

The parent waits for a clean exit and a publication replacing the
sentinel at offset zero. A scalar child publishes its count after the
worker barrier. Only the parent prints the checked sum. For top-K byte
counts, offset eight carries the address of the original shared arena.
Each pass allocates a separate 1,284 MiB virtual arena. After ranking,
the child copies at most K whole records into the original arena, fixing
their length pointers. At most 8 × 64 × (1 MiB + 64 bytes) fits within
the 892 MiB record area. Each copy also checks its end offset at runtime.
The parent recovers K from the result page, disables child publication
and reuses the ordinary ranking loop. A key outside its local top K
cannot outrank the global Kth count. Ties remain unordered. The parent
never needs to hold two passes' full sets concurrently.

For grouped DISTINCT at 7568–7607 the partition hash uses the byte key
alone. All its measure values reach one child. That child allocates a
fresh pair set at 5950. In v47 the child writes twice the final count
plus one for each copied winner at 12152–12154. The parent discards the
low bit during global ranking, just as it does for single-pass results.
A selected key with only NULL measures therefore survives with count
zero. Two saved argv pointers occupy the otherwise unused second measure
descriptor. This mode excludes paired measures and second predicates.

All limits are per query or worker as indicated. Anonymous reservations
are demand paged. Input mappings, page tables and other process overhead
also affect memory pressure. These checks do not guarantee recovery
from host or container OOM termination.


### Adaptive frequency ranking

`*a` uses the same parent and child layout. The suffix at 7942–7944
maps to 48 after the subtraction at 6468. This value selects adaptive
execution and cannot be an ordinary 1, 3 or 7 partition mask.
Only explicit byte-key counts with one predicate on the key and K from
1 to 64 can enter. The outer parent never interns a key. Its unused slot
region [4,36) MiB holds 2^22 aligned 64-bit counters, initially zero.
The result page gains a cutoff at +16, a retry flag at +24 and an
allocation failure marker at +32. These all start at zero.

1. At 7950–7957 the top 22 bits of the mixed hash select a counter.
   The reference is the address plus eight so the ordinary page loop
   subtracts eight before incrementing. It counts selected occurrences,
   including dictionary repetitions. A dictionary entry with no rows
   does not increment any counter. Rejected values have zero references.
2. After the worker barrier, 7968–7977 sum the counters and store
   T = floor(selected rows / 65,536). A bucket must have more than T
   occurrences to enter pass two. At most 65,535 buckets can qualify.
   A bucket can contain many keys, so this bound alone does not prove
   that their records fit. The second child reads the immutable counters
   and interns qualifying keys with full byte comparison in its own arena.
3. At 7978–7985 the Kth count is zero until the list is full. If T is
   zero, no selected value was skipped. Otherwise the Kth count must
   reach T. Every skipped key is bounded by its bucket total, at most T.
   Equal counts have no secondary order. Only a certified list can enter
   the parent's record area. The argument assumes immutable inputs.
4. A failed proof leaves the parent's record cursor unchanged. The
   coordinator at 7987 resets the ordinal and selects mask 7 for eight
   ordinary partitions. A candidate record allocation failure at 5662
   marks +32 before exiting. A failed child can trigger a retry only
   with this marker in adaptive mode. A failed regular pass, missing
   publication or other child error produces no partial output.

[Static checks](../tests/check_columns.py) guard the offsets, loop bounds
and branch destinations. The [diagnostic control](../tests/check_buckets.py)
checks a separate reader that reports child state on stderr after the
worker barrier. It is excluded from timings.

### Compound row-group pruning

At 5184 and 8293–8296 any OR prefix bypasses independent rejection.
8372–8389 select an archived clause if neither fixed slot owns the column.
For a pure conjunction, 2664–2718 recognize
the existing signed INT32 or INT64 maximum and minimum prefix. Missing
or reversed bounds fall back to scanning. FLOAT and DOUBLE do not pass
the physical width test. X0 remains the original metadata cursor.

The relation list has 1–16 records of 16 bytes each, in [0x280,0x380)
or [0x500,0x600) on the stack or [144,400) in a vector record. Its end
comes from the bounded argument parser.
At 8022–8046 the reader constructs a set of possible outcomes per
cutoff. Bit 0 means the maximum exceeds the cutoff, bit 1 means the
cutoff lies in the closed interval, bit 2 means the minimum is below
it and bit 3 always permits NULL. Intersect with the requested outcomes,
then fold the resulting booleans left to right using the same AND and OR
flags as the row loop. A false result proves no row can pass. A true
result is only permission to continue decoding. Two comparisons can
each be possible without any one row satisfying both. As before,
statistics are trusted and payloads in skipped groups are not validated.

### Dates, scaled decimals and IN membership

The INT32 path at 4420 accepts a converted DATE at 4383–4388 only
after excluding the measure ordinal. The stored value is signed days
since 1970-01-01. Filtering reuses the existing signed comparison loop.
TIMESTAMP_MICROS keeps its independent INT64 width check. Instructions
8015–8021 also admit legacy converted types UINT_16, UINT_8 and INT_8
after checking physical INT32. Their full ranges fit a signed 32-bit
word. UINT_32 and UINT_64 still require different interpretation. An
integer day number carries no date semantics unless the writer assigns
a DATE annotation.

The schema path at 6196 checks the 13-byte range after the DECIMAL
converted type before reading scale, precision, repeated logical fields
and terminators. It validates matching encodings, physical width, scale
and precision. Each decimal literal enters the signed integer parser
with its decimal point removed and a width of up to 18. The record
index is checked before a width byte is stored at 6845. The second
filter is parsed first and copied with its own widths. At schema binding
6332–6341 consumes each width, rejects excess precision and multiplies
by ten for each missing place with signed multiply-high checks at 6323–6326.
Any nonzero width left after binding rejects fractional input for other
types. The scalar and extended
printers insert the decimal point while emitting digits backwards. At
most 18 fractional digits are needed. Counts and integer keys use the
existing unsigned or signed formatting paths.

### String membership

The instruction numbers below refer to v43. In v44 the extension at
11033–11094 moved to 11345–11406. The grouped-pair audit checks the
unchanged instructions and every connection to the original scan.

In v43 each IN cache starts at zero at 6355. A single member stores the
sentinel 1 and uses the original byte comparison. At the first comma,
11033–11040 count the remaining separators through the NUL terminator.
N members require 8 + 65,536 + 24N bytes, including empty entries at
either end or between consecutive commas. The mapping is anonymous and
private. The saved cache pointer X2 is eight bytes past its beginning.
The bitmap at X2−8 starts at zero. Each term sets one bit selected by
its byte length modulo 64. Both shifts use a 64-bit register. A clear
bit rules out the value. Matching lengths modulo 64 still need the
complete test.

The next 8,192 words are bucket pointers. At X2+65,536 each 24-byte
entry stores its immutable argv address, full byte length and previous
bucket head. No copies of terms or writes to argv are needed. Construction
saves 96 bytes on the stack and adjusts the stage and cache offsets.
Lookup saves 16 bytes. Both use the same hash at 6415 and keep its low
13 bits. At 11050–11070 each candidate must match the full length.
Short keys use a bounded byte comparison. For lengths at least eight,
11083–11094 compare full words back to the first word at offset zero.
The last overlap may repeat bytes but cannot skip or extend the slice.
Empty keys require no payload load. Every mismatch follows the saved
link. The restored X2 and X30 are common to both exits. Caches are
per predicate, immutable after construction, and live until process
exit. See [packed checks](../tests/check_membership.py) and
[collision and length tests](../tests/string_filters.py).

## Compact Protocol footer order

The reader saves the original footer boundary at 8469. Preflight walks the
mapped footer with a maximum nesting depth of 16. The ordinary delta-only
path requires the final STOP at the declared end and allocates no scratch.
An explicit field tag unwinds preflight to the saved SP and restarts from
the original bytes. Each worker keeps a private, anonymous read/write
mapping sized to its largest reordered footer so far. A larger one releases
the previous scratch first. The first schema has a separate lifetime.
Instructions 8512–8515 detach that buffer from reuse, so the canonical
schema can survive later scans and worker forks. All mappings die at exit.

The second walk indexes each struct in a 512-byte stack block with
16 bytes per field. Slot zero is unused. Field IDs 1–31 have a bit in
X8 and a saved source pointer and type. Reject duplicates, invalid tags
and sorted gaps over 15. Emit the lowest remaining ID first, checking
each write against the original footer size. Lists preserve element order.
Binary values remain opaque. The maximum nested stack cost is less than
9 KiB and is released before decoding. A list cannot claim more elements
than remaining bytes. Inline Boolean lists are unsupported.

The schema and chunk reader see the normalized cursor and end. Instruction
8516 restores X21 to the raw footer boundary before any page scan, so
a temporary allocation cannot enlarge the permitted file range. The
[packed-code audit](../tests/check_writer.py) checks the changed instruction
set, frame, allocation, guard branches and transitions. The frozen v30
reader still undergoes the full masked counter and record-layout audit.

### v32 grouping diagnostics and experimental first banks

The [diagnostic reader](../benchmarks/rank-v32.hex) records parent launch,
reap and small-K walk boundaries plus each worker's entry and exit. These
hooks are absent from the deployed reader. The event routine at 8832
reserves a 256-byte aligned stack frame below a saved 16-byte link-register
slot. The first 32 bytes hold counter ticks, frequency, PID and return
address. The next 32 hold the low halves of v27–v30. Each worker starts
with zero counters and increments duplicate 32-bit lanes using v31.
The harness reads one lane per counter and ignores parent counters.
Limit measurements to fewer than 2^32 increments of each counter per worker.
Linux ARM64 getrusage writes 144 bytes at +64. The single 208-byte stderr
write ends before x0, x1, x2 and x8 saved at +208 through +239.
[Packed checks](../tests/check_rank.py) compare each instrumented image
with its own reader and check the hooks, branches and stack layout.

The early experimental byte readers in the ranking harness use 128 MiB
of eight-byte slots. For a
first bank with B = 2^20, 2^21 or 2^22 slots, the first index i is below B.
The switch address relative to the slot base is 8(i + P), with P = 4 or
16. A mismatch before that address must skip the clear at the end of the
switch path. On reaching the threshold, subtract 8P to recover 8i,
then restart at slot B + (2^24/B − 1)i. Its maximum is below 2^24.
Clear the threshold exactly once and mask the byte offset to 27 bits.
The [bank checks](../tests/check_banks.py) verify this branch and arithmetic.
A [controlled fixture](../benchmarks/vm/rank_data.py) puts 27 unequal
seven-byte keys on the same path under both final hash mixes.

### Experimental fixed-argument sessions based on v47

Only the separate `session-*` programs use the following protocol and
addresses. Their [static checks](../tests/check_session.py) compare
the 12,155 original instructions with v47. One byte `.` requests a new
file query with the original argument list. After the query and cleanup
the coordinator writes a line containing a single dot. EOF at a request
boundary stops the session. Any invalid request, query failure, signal
death, failed wait or cleanup error ends the session. A failed request
never authorizes another request. This protocol reserves standard input
for control. The ordinary file reader retains its existing interface.

At 12288 the single-threaded coordinator obtains a private 4 MiB mapping.
X19 and TPIDR_EL0 identify its base. The engine uses no runtime TLS and
none of its clones sets a new TLS pointer. Clones sharing the VM inherit
the directory. A fork with a separate address space receives its own
private copy, and those mappings go away with that process.

| Offset | Purpose |
|---|---|
| 0 | Atomic byte cursor for the mapping directory |
| 8 | Request byte or completion line |
| 16 | Wait status |
| 24 | Persistent byte workspace pointer |
| 32 | Workspace touched during this invocation |
| 48–63 | Untouched pair of zeros for the child’s integer registers |
| 64–524351 | Up to 32,768 address and length pairs |
| 1 MiB to 1 MiB + 64 KiB | Inaccessible guard |
| 1 MiB + 64 KiB to 3 MiB | Child stack, discarded after each invocation |
| 3–4 MiB | Fresh copy of argc, argv pointers and the NULL terminator |

The coordinator never descends onto the child stack. It checks the
number of copied words against 131,072 and passes a 16-byte aligned
initial SP to `clone(CLONE_VM | SIGCHLD)`. The child has its own file
descriptor table. Its stack begins with argc at 3 MiB. The immutable
argument strings remain on the original Linux stack. Instructions
12385–12400 reset X1–X30 and enter the original frame allocation with
the zero return value from clone in X0.

All 19 original mmap sites have explicit return paths at 12212–12287.
Each saves the link register, calls 12155, restores the stack and
branches to the original next instruction. Only successful calls enter
the directory. A compare-free exclusive increment gives each caller
a separate 16-byte slot. Bit 19 set before reservation fails the query.
This limit also counts input mappings already released during a call.
The coordinator reads no slot until successful query exit after all
workers have finished. The coordinator's own stack, control memory and
workspace predate every recorded mmap and survive throughout. No
fixed-address replacements occur. Cleanup unmaps the reported ranges
in reverse order. Ranges already released by the reader can overlap
other disposable ranges of that same call. Unmapping an already free
range is permitted. No new calls allocate memory during cleanup.

At 11553 only the existing private-byte launch path may substitute the
1,284 MiB anonymous workspace. The ordinary shared and mixed-launch
paths keep the original maps. A cancelled publication still sets the
usage mark for cleanup. The `session-fresh` control always uses the
ordinary mapping. The `session-drop` control discards the whole workspace.
The `session-keys` reader discards the first 132 MiB and the final 260 MiB,
including all slots, ranking directories, counters and output fields.
`session-slots` discards the first 4 MiB and explicitly zeros the next
128 MiB with paired stores at 12183. Both retain the old record pages.
The first and last byte of every retained slice are inside the original
1 GiB extent. These pages can contain old data, so this experiment
assumes a single trusted caller. It does not erase sensitive data.

No slot from an earlier request remains live. In every new reservation
5575 initializes both pointer and zero count. Instructions 12176–12178
clear the count of the remaining padding before recording its length.
Consequently lost insertions and padding cannot introduce a nonzero
result during ranking. The poison variant fills the preceding range
with all ones, after checking both bounds. Caller-visible bytes still
require a newly written length and payload. Tests replace files behind
the same names between requests to exercise that invariant.

### Experimental mixed requests

The separate `channel-*` readers use the same child, file handling,
directory and acknowledgement as the fixed-argument sessions. A request
begins with eight ASCII decimal digits giving the exact payload size
in bytes, followed by NUL-terminated arguments including a terminator
after the last argument. The caller supplies everything after the
program name. Empty arguments are distinct from missing arguments.
The size must be between 1 and 1,048,576. At most 65,534 arguments
fit the protocol. The ordinary parser enforces the query syntax.
Only EOF before reading a new header is a clean stop. Partial headers,
truncated data, missing terminators and bad commands terminate the
session with status 2. A reply is complete only after a line containing
a single dot. The caller must discard an incomplete reply.

The control map grows to 6 MiB. The guard and stack are unchanged.
The eight-byte request field at +8 holds the header. The argument
vector at +3 MiB starts with argc and the original program name.
Bytes at +4 MiB hold the payload. A full vector including its NULL
pointer is 524,296 bytes. The largest request ends at +5 MiB.
The parser at 12401 retries interrupted reads, consumes short reads,
and never accesses the end pointer. The cleanup at 12198 discards
the entire region from the top of the stack guard to +6 MiB.

`channel-small` clears 16 MiB of slot words starting at +4 MiB and
discards [20 MiB, 132 MiB) in the byte workspace. The first three
probes after the last legal starting position can cross that boundary.
The explicit stores and page discard clear both sides. See the
[packed checks](../tests/check_channel.py) and
[input replacement test](../benchmarks/vm/channel_edges.sh).
The same single trusted caller restriction applies to every request.

### Experimental PLAIN length bound

`plain-cover` and `plain-early` inspect a PLAIN page of N defined
strings after selection of the direct loop. Before the first length
load, they check that 4N is representable and the input covers at
least that many bytes. With r values remaining, X6 is the original
end minus 4r. The cursor in X0 is at most X6. Each four-byte load
advances both by four. A payload can only advance the cursor as far
as the new X6. For empty values the cursor already satisfies the bound.
At r = 0 the original exact end check still applies. The
[register walk](../tests/check_plain.py) checks that the drain, hash
and publication code leave the bound intact.

### Experimental quotient set

For scalar byte DISTINCT, `quotient-*` adds 128 MiB and one page to
the optional private 1 GiB mapping. At 12245 the coordinator stores
the extension base at +96 before publishing the mapping. A shared or
failed private launch uses the normal representation. Any key longer
than five bytes also keeps the ordinary path. These experiments
are separate from the sessions and the installed reader.

The high three bits of a 43-bit word encode length plus one and the
low forty carry the raw little-endian payload with zero padding.
Two shifts and an odd multiply permute the 43 bits. Separate the
low B bits i from the upper bits q. For B = 20 or 22, the entry
stores q and a one-based probe number plus a presence bit at bit 31.
The primary slot for probe p = 1 through 4 is i + p − 1. The next
128 positions use 2^B + (2^(25−B) − 1)i + s + p − 5. The displacement
s is zero or the low two bits of q. For a fixed q and p each slot
location corresponds to exactly one i. Equality of the word without
the presence bit at the same slot therefore proves exact key equality.
After 132 occupied unequal entries, that key takes the ordinary path.
Slots never move or disappear, and only the presence bit can change.

The extra page covers the final spill beyond the last slot. A tagged
reference to a four-byte compact entry has bit zero set. A dictionary
entry only contributes on actual selection. Atomic marking and
insertion each increment the local count only after a successful
exclusive store. The [static tests](../tests/check_quotient.py) check
the recovery rule and [fixtures](../benchmarks/vm/quotient_data.py)
put different keys on identical paths, adjacent positions with equal
quotients and the last starting position.

### Experimental direct offsets and compact reduction

The grouped DISTINCT and composite paths in `stream-direct` write one
32-bit offset per input row when the PLAIN byte group column is fully
defined and the predicate excludes empty keys. Skipped keys write zero.
The 16-entry queue at scratch +32 MiB retains its 16-byte records.
The second, disjoint destination array reserves bytes 256–511 of the
same scratch region. Each eight-byte pointer occupies the first half
of a 16-byte slot. The last pointer spans bytes 496–503.
The producer stores a destination at the advanced
queue pointer plus 240, with X3 advancing by four per input row.
The consumer uses the same address after loading the record and
subtracts the byte arena base plus 16 from the resolved length pointer.
Record offsets stay below 1 GiB. Final partial batches drain before
measure decoding. The ordinary scalar consumer, dictionary and
definition-level cases keep their original paths. See the
[offset tests](../tests/check_stream_direct.py).

In `reduce-index` each private reducer entry holds a 12-bit tag and a
20-bit one-based distance from the partition end. Distance is measured
in 16-byte pairs. The largest partition is 8 MiB, or 524,288 pairs.
Zero still marks an empty slot. The producer barrier makes the log
immutable for the lifetime of the private set. Every tag match loads
the original pair and checks both 64-bit fields before skipping an
increment. The set has the original number of slots and occupies at
most the first 4 MiB of the 16 MiB scratch area. The cache at +16 MiB
and the full shared replay path retain the original addresses.

`direct-index` contains both changes. `direct-index-next` adds the
same optional second prefetch as `direct-next`. The extra prefetch
address for index i is byte arena base + 20 MiB + 8i and is below
52 MiB. Both queues overwrite X5 and X15 before reuse. No data from a
prefetch can decide equality. See the [liveness check](../tests/check_direct_next.py)
and [combined branch check](../tests/check_direct_index.py).

### Experimental scans of absent references

`absent-eight` and `absent-lanes` extend the measure loop only when
definition levels are inactive and the current offset was zero. X11
includes the current row, so the eight-offset load needs X11 ≥ 9.
The first reader checks two four-word spans for all zeroes. The second
uses unsigned saturating narrowing on the eight offsets. Every nonzero
offset remains nonzero in its byte lane. The number of trailing zero
bits in the low 64 bits divided by eight, rounded down, gives the
number of rejected rows before the next selected row. The all-zero
case returns eight. No branch skips beyond the current page. V2 and
V3 leave the adjacent-pair test in D0 and D1 intact. A skip of n
advances the reference pointer by 4n, the measure cursor by 8n and
the logical position by n. The original four-row and scalar tail checks
handle shorter spans. See [the instruction and mask audit](../tests/check_absent.py).

### Experimental Snappy store order

The `store-high`, `store-split` and `store-both` readers retain the
129-byte input guard, 128-byte output guard, tag table, overlap checks
and decoder registers. Each command copies 64 physical bytes and
advances the output pointer by the validated logical length. The
upper half can move first because literals have a separate source,
and every copy admitted by the loop reads all logical bytes from the
already produced prefix. Excess writes can only affect other excess
bytes within the bounded output. The second command starts after the
first logical value and can use that value for its backreference.
The two split-store images move the short end from 8712 to 9768 and
retain the original input-end comparison. The [packed checks](../tests/check_store_order.py)
verify every modified word, transfer range and short-end target.

### Experimental scalar byte records

The `exact-slim`, `exact-sign` and `exact-dense` trials keep the
existing 1 GiB DISTINCT map. The low 27 significant offset bits still
recover an aligned length address. The payload immediately follows the
four-byte length. Slim keeps an eight-byte presence word before the
length. Sign and Dense use bit 31 of the length word. The one-MiB key
bound leaves that bit free. A length comparison masks only this bit
and an equality check still reads every payload byte.

Slim and Sign use a 32-byte minimum stride. Dense can admit an 8-byte
record. To keep a free slot in the 2²⁵-entry index, a separate counter
at map +3 MiB charges 256 records per claim. Its upper bound of
29,229,056 is the largest number of original 32-byte records that
fit in the 892 MiB arena. Charges include unused reservations and
abandoned publications. There is no compact record walk. Only the
scalar counter is merged. See the [stride and admission checks](../tests/check_exact_marker.py).

### Experimental first occurrences

On v47's fused PLAIN path, X1 is zero and X16 is nonzero only for
scalar DISTINCT. Other consumers retain an explicit destination in
X1. In `publish-first`, a fused producer writes one at length address
minus eight before releasing the slot. A failed exclusive store retries
without counting. If it finds the slot occupied, it resets its own
unpublished record count to zero before looking up the winning entry.
The reset prevents an extra group in the parent's walk. A winning
scalar insertion adds one to its worker count. A winning frequency
insertion already has its first count. Both continue through the
ordinary batch drain, which replaces X10 before reading it.

`publish-sign` and `publish-dense` set the presence bit at allocation
only for a fused PLAIN scalar key. An unreferenced dictionary entry
retains a clear bit. A hit on an existing record still uses the ordinary
atomic marking loop. A failed publication has no reachable entry to
count. The compact layout is never walked. A separate diagnostic uses
D16 to remember the last slot it forced to lose. Other diagnostics
clear the exclusive monitor or interrupt on an observed transition.
The [branch checks](../tests/check_publish_first.py) and
[mixed-order fixtures](../benchmarks/vm/publish_check.sh) test both
forms. These changes are specific to the v47 meanings of X1 and X16.
The direct offset loop must be checked separately before integration.

### Experimental adjacent byte keys

`neighbor-set`, `neighbor-wide` and `neighbor-all` compare a selected
nonempty PLAIN payload with the last active key of the private queue.
The bounds at 10047–10054 precede the comparison. At 12157–12163
X12 must be past the queue base in D24. The previous pointer is at
X12 minus 16. Its four-byte length at pointer minus four was already
validated, including the 1 MiB admission limit. Equal lengths are
required before loading any byte of the previous payload. The vector
loop at 12166 covers a length of at least 16 from its end back to
offset zero. The short loop at 12176 compares all remaining sizes
byte by byte. An unequal key takes the unchanged interning path.

The queue holds 16 entries. The drain resets X12 to the base even
when the next value is identical. No pointer survives a page change.
Scalar-only `neighbor-set` omits an exact duplicate because the first
queued copy already supplies its presence. `neighbor-wide` collects
copies only for lengths of at least 16. `neighbor-all` covers every
nonempty length. Rejected empty values are never part of a run.
Scalar empty-prefix queries retain the first physical empty value.

The latter two readers store additional copies in the upper four
bytes of the queued hash, between offsets 12 and 255 inclusive.
The first index and tag use only bits 0–26. On a 32-bit carry, the
next key gets its own entry. At 12192–12194, after a frequency lookup,
X9 receives the zero-extended extra copies plus one. This addition
uses 64 bits. Each of the three paths at 10077, 10101 and 10104
uses that exact weight. The next key restores X9 from its length
field. No published record, counter or global hash slot changes layout.
See [queue checks](../tests/check_neighbor.py) and the
[runtime comparator and cache witnesses](../benchmarks/vm/neighbor_check.sh).

### Experimental composite counter caches

Only the composite frequency path uses this private per-page cache.
X30 is the group base minus one on entry. The cache starts at
X30 + 1 + 44 MiB, exactly 588 MiB above the scratch base. A cell
holds a shared counter address and an uncommitted 64-bit count.
Both words are zero on first use. The read at 11295 checks the full
address. A zero count address is never a valid destination.

| Map | Locations per index | Index bits | Span |
|---|---:|---:|---:|
| v47 | 1 | 10 | 16 KiB |
| counter-wide | 1 | 11 | 32 KiB |
| counter-half | 2 | 9 | 16 KiB |
| counter-two | 2 | 10 | 32 KiB |

On a conflict the two-location readers add 16 bytes at 12155
and compare the entire second address. A new or matching counter
uses 11299. A second mismatch goes to the existing exclusive update
at 11302. No live counter can be evicted or reassigned. At page end
the owner advances by 16 bytes per cell, performing one shared
addition for each occupied cell. Both words clear after a successful
addition. The new upper bound is still below 589 MiB, where the
separate key queue begins. These maps are disjoint from the group
references above 592 MiB.

Four untimed readers keep 64-bit counts at offsets 832–863 in each
worker's 4 KiB result slot. The flush and direct events occur after
the exclusive update succeeds. The parent emits all eight records
only after the worker barrier. The [layout audit](../tests/check_counter_ways.py)
checks each changed instruction, cell range and return target.

### Experimental reuse of resolved group references

`adjacent-wide` compares selected PLAIN keys of 16 or more bytes and
`adjacent-all` compares all selected nonempty keys. They start from
`stream-direct`. Instruction 12183 checks bit zero of W17, set only
for direct group offsets. At 12188 the first entry of every batch
goes through the regular hash. The same full comparison as in
`neighbor-all` can mark a later entry as a repeat. Each such entry
gets its own queued pointer, marker and destination. This preserves
intervening empty rows, independently changing measures and NULLs.

On a repeat the pointer is the preceding payload and the queued word
is all ones. For new keys, 12217 clears the upper 32 bits of the hash.
All 27 relevant bits remain intact. The marker at 10551 branches to
12177 using the prior resolved length address in X15. Only the offset
calculation repeats. No pointer crosses a queue boundary, even when
a run is longer than 16 keys. `adjacent-off` keeps marker handling
and skips collection-time comparisons. The [lifetime checks](../tests/check_adjacent_group.py)
cover X15, both destination addresses and every changed branch.

### Experimental Snappy transfer widths

The `window-short`, `window-medium` and `window-full` images do not
change the working memory. The original guard requires at least 129
compressed bytes and 128 output bytes. Instructions 8703–8706 load
the second tag, the first 16 bytes of the **first** source, the
second length and two operand bytes. The advance to the second tag
is at most 61 bytes. Even the second literal has room for a 64-byte
load. Each copy can write up to 64 bytes, but only the logical
length advances the output cursor.

Instructions 8707–8709 choose one width for both copies. If the
first length exceeds the allowed length, CCMP sets carry and clears
zero, selecting the full path at 12155. Otherwise the comparison
uses the second length. A zero second length is a sentinel for the
scalar decoder. Both paths still consume the second tag and require
the literal and copy checks before use. An invalid offset cannot
change the end of the produced prefix. The second payload loads at
9757 or 12178 follow the first store and use the advanced output
pointer. The validation and logical lengths keep speculative bytes
ineligible for later commands. The [packed checks](../tests/check_window_pair.py)
verify every combination of tag lengths and the negative controls.

### Experimental launch controls

`launch-cli` jumps from the entry point to the normal exit at 70.
`launch-frame` parses a complete request and branches directly to
the two-byte acknowledgement at 12374. `launch-child` also starts a
child using the existing guard and stack, then exits the child at
12385 before any query. The coordinator still waits and releases
the disposable area. All three [probes](../tests/check_launch_cost.py)
have the same executable length as their respective readers.
They return no data and cannot execute queries.

### First occurrence in the combined reader

In `fused-sign` the scalar length and presence word moved from
instruction 12155 to 12206. The offset queue, reducer index,
secondary prefetch and scalar allocator have disjoint code. The
scalar test still comes from the mapped base at SP+0x640.

`fused-once` premarks only a PLAIN scalar record with X1 zero.
After successful publication, X1 selects dictionary references,
then bit zero of W17 selects direct row destinations. Only the
remaining scalar case with X16 nonzero may advance the private
total once. A direct group uses X16 as its offset base. Missing
that distinction would leave an output cell unwritten. The scalar
base is page aligned and its low bit is clear. The [packed
checks](../tests/check_fused_sign.py) verify the dispatch, record
layout and forced failed exclusive. A failed store retries with
the original reference, destination and mode registers intact.

### Two independent Snappy sources

`sources-order`, `sources-late` and `sources-early` use the existing
129 input and 128 output byte guard. X13 holds the original output
pointer and X4 the next destination. Q0–Q3 retain the first transfer.
Q8–Q11 hold the second. These are internal scratch registers. The
[packed checks](../tests/check_sources.py) follow the three decoder
calls through the register uses in the reader.

In the first image, the second copy distance must cover its own
length and the first store precedes that read. In the other two
images it must cover **both** logical lengths. The upper bound is
the prefix through the first command. This means that the second
logical source ends at or before the first destination. Excess
vector lanes are bounded but never contribute to output. Only the
last image brings the second loads ahead of the first stores. The
slow path at 9766 stores the first result, moves the output cursor
by its logical length and resumes at 1257 with the second tag
already consumed. The [fixtures](../benchmarks/vm/sources_data.py)
straddle the bound by one byte on either side.

### Parallel byte hash experiment

The [checked pair loop](../tests/check_lanes.py) in `lanes-pair`
reads the same 16-byte spans as `last-twice`. For lengths below 16
the ordinary short path is unchanged. Otherwise, reserve the final
block at end minus 16. Work backwards from that boundary to assign
the preceding blocks alternately to X13 and X0. Read those blocks
in ascending address order. X0 starts at zero and X13 at the
length. Instruction 12155 rotates X0 and folds it into X13 before
the last load. Instruction 12156 recovers the start pointer from
the end and the validated size. The serial control keeps X0 at zero,
so its hash agrees with v47. Through length 32 both images use that
same hash. There is no additional persistent or scratch memory.
Partition assignment can change. All passes use the same loop and
still require byte equality.

### Experimental checksums for byte keys

In the standalone `stripe-*` readers, 12155–12167 walk the initial
Linux stack before any frame allocation. Skip the argument and environment
arrays and look for [AT_HWCAP](https://raw.githubusercontent.com/torvalds/linux/master/include/uapi/linux/auxvec.h).
Only bit 7, [HWCAP_CRC32](https://raw.githubusercontent.com/torvalds/linux/master/arch/arm64/include/uapi/asm/hwcap.h),
allows the checksum path. See the [kernel guidance](https://docs.kernel.org/arch/arm64/elf_hwcaps.html).
The standalone reader owns TPIDR_EL0, uses no libc thread state and
never supplies CLONE_SETTLS. Do not share this register with a session
runtime or an embedding application. A missing capability leaves the
original scalar path. Short strings below 16 bytes use the original loop.

For each eligible key the first eight bytes per block feed CRC32 and the
next eight CRC32C. The two schedule variants cover identical bytes and
include one final block ending exactly at the checked end pointer.
Full length and payload equality are mandatory even if both the initial
slot and the tag match. No additional scratch or persistent data is
required. See [packed checks and negative controls](../tests/check_stripe.py).

### Early lookup of the composite pair

The `match-early` reader uses 1,024 32-byte cells at group base +44 MiB
for composite counts. `match-more` uses 2,048. Both end before the
reference stream at +48 MiB. Each cell holds the counter address, a
pending count, the resolved group pointer and the complete signed
integer. The last two words must both match before adding to the count.
Only the all-defined loop uses this shortcut. Empty cells are populated
after resolving the exact pair. A different pair goes through the
ordinary lookup. Both halves are cleared on flush. See the
[counter checks](../tests/check_match.py).

### Lending pages from an unmasked primary scan

The experimental `lend-*` and `share-*` images reuse the cursor at
slot +512 and the existing token pool. Only Snappy V1 PLAIN pages
are eligible. ID and V2 pages stay on the owner. Each helper needs a
successful shared-address-space launch with the original guard and
private scratch. If that fails, the owner retains the work. SP+0x188
contains the owner scratch base. At 12197–12202 a child subtracts it
from the logical cursor and adds its own base. It starts with no private
arena reservation and X7 zero. Only a successful helper contributes
to a 64-bit subtotal at offset 832 in the owner's 4 KiB result slot.
The owner reads it once after the wait and clears the word. A failed
child rejects the query without producing a result.

In [scalar DISTINCT](../tests/check_lend.py) only first occurrences
contribute to the result. In [grouped scans](../tests/check_share.py)
the group base at SP+0x78 stays on the owner. At 12224–12238 the base
must equal owner scratch +544 MiB and the explicit byte group must be
the sole predicate column. At 6084–6090 each claimant writes references
at owner scratch +592 MiB plus four times its starting logical row.
Skipped rows occupy zero words. The monotone cursor partitions logical
rows even on pages with NULLs. The independent integer measure pass
starts only after the owner has reaped all helpers. Separate diagnostic
images reuse the child’s two private pair cursor words at SP+0x650
and SP+0x658. No child enters the measure pass.

The first claim can fail before the child reads another page header.
In that case 8819 stores X14 into SP+0x30. Leaving the owner's page
end in X14 can undo the rebase and produce a wrong address at the
four-offset store 12119. The corrected grouped readers, `lend-fixed`,
`direct-lend` and `direct-pages` route the new cursor through 8873–8874
to compute X14 from X12 and the page length in X11. The owner retains
its own end. The [loss test](../benchmarks/vm/share_check.sh) forces
the child to skip its first eligible page. The negative control
`share-stale` detects a stale end before allowing any write.
The original scalar trials remain archived with their original
checksums. They do not write group offsets. The combined experiments
use the corrected scalar reference for the same coordinate system.

### Interior Snappy transfers with multiple registers

The `block-*` experiments change only the two guarded moves at 8703
and 9757 of v47. Before decoding the first tag, 129 compressed bytes
and 128 output bytes must remain. Each short literal uses at most
61 compressed bytes including the tag. Loading 64 bytes after the
second tag thus needs at most 126. A copy reads from earlier output.
Its logical source ends at or before the destination, and even a
speculative 64-byte read cannot pass the guarded output end. Both
stores advance X13 by the checked length in X16, including the
register post-indexed ST1 in `block-step`. The first store completes
before the second command reads the result. No alignment assumptions,
new allocations, or extra padding are required. V2 and V3 are scratch.
The [static check](../tests/check_block.py) verifies the register list
and checks caller liveness with the equivalent explicit loads because
Capstone omits part of the LD1 list in its register-access summary.

### Copying an unpublished byte record

All three `move-*` trials keep the slot, stride, capacity checks,
tag and publication of `direct-index-next`. X0 remains the original
key, X9 its checked length, X15 the new record's length address.
X5 starts at X15+4. Lengths below 32 keep the previous copy. For a
longer key, the last possible start of a vector pair is length−32.
The descending copy decrements that offset by 32, clamping at zero.
The ascending copies start at zero and move by 32 until the next
start is at or beyond length−32. The final pair starts at length−32
even when this overlaps the previous store. Q0 and Q1 are already
scratch in byte lookup. After the last store, control returns to 5432.
No source read or destination write uses allocator padding. The
non-temporal alternative changes only the two STP instructions to STNP.

### Reclaimable key pages between queries

In `channel-free`, cleanup first waits for the request child and
checks success, releases query mappings, clears the child stack
and discards the first 132 MiB of the workspace. Only a used private
workspace reaches 12369. The call to 12179 offers the half-open
range [132, 1024) MiB to Linux with MADV_FREE. The remaining 260 MiB
is discarded as before. No advice runs during a scan. The same
new-record and padding initialization as `channel-keys` is mandatory.
The hint is optional and its failure leaves those pages available for
reuse. Fresh writes cancel pending reclamation for the page. Old
contents may survive until then, and should be treated as sensitive.
Restrict trials to a single trusted client. See [madvise(2)](https://man7.org/linux/man-pages/man2/madvise.2.html).

The `channel-hard` control asks for immediate discard. The `channel-miss`
control requests an invalid advice number. Two additional controls
exit after the expected return code and before acknowledging the
request. These checks distinguish syscall behavior from an unchanged
result. Linux may still count reclaimable pages as resident.

### Experimental worker counts and combinations

`crew-four` and `crew-six` change two words in `direct-index-next`.
Instruction 4428 sets the producer limit N and 4748 makes fewer than
N input paths use the shared row-group cursor. Forced row-group mode
still uses N producers. Otherwise the shared file cursor starts
after exactly N file occurrences. The original eight result slots
and all scratch, guard and page handoff bounds remain valid. Slots
above N stay zero and do not offer work. X20 counts successful
producer launches. Three untimed copies require precisely N at 2494.
The parent can later start at most N−1 reducers and includes all N
result slots in the merge. See the [launch audit](../tests/check_crew.py).

`direct-lend` and `direct-pages` keep the 51 appended words in
`direct-index-next` at 12155–12205. The 69 instructions that offer
scalar pages move to 12206–12274. Their five hooks are disjoint from
all queue and reducer changes. Instruction 12239 selects one helper
or up to three. The owner still drains at result offset 832 only
after all exits succeeded. No additional saved register, frame,
slot or mapping is required. The [composition test](../tests/check_direct_lend.py)
checks every moved instruction and all local and external edges.

### Testing two vector accumulators for long byte keys

`vector-wide`, `vector-full` and `vector-long` compare the validated
length to 32, 64 or 128 at instruction 12155. Below that length
the v47 byte hash is unchanged. Above it or at equality, 12159–12161
reserve 80 aligned stack bytes for Q8 through Q12. There is no call
or system interaction while this storage is in use. At 12165 the two
16-byte loads cover a 32-byte interval. The cursor advances by 32
or to the last possible start, whichever comes first. Equality
with the end pointer terminates the loop before another load. A
partial final block therefore overlaps the preceding block without
reading past the value. Every key byte is read at least once.

The two 128-bit vectors each contain four independent 32-bit
products. Between multiplies, the two halves are permuted by
seven and eleven bytes. Instructions 12178–12180 combine both
halves and extract two words. All five saved registers are restored
before the scalar finalization. Every lookup still requires full
length and payload equality. The hash can affect partition assignment,
so the same implementation must be used for every pass of the query.
The [packed checks](../tests/check_vector_hash.py) include all lengths
through 1 MiB. The diagnostic images compare the stream of hash values
and lengths to an [independent reference](../benchmarks/vm/vector_data.py).
The image dropping the second half must fail that comparison even
if the distinct count remains correct.

The `twin-*` experiment uses the exact same block loop. Instead of
combining the vectors with XOR, 12178–12183 feed the first two
64-bit words through the scalar step. At 12184–12192 the other
two words follow, with the first result in X13. The vector restore
now starts at 12186. No additional memory is used. The
[instruction test](../tests/check_twin_hash.py) compares both steps
with v47 and checks the trace and missing-operation controls.

### Measuring private worker scratch

In the untimed `channel-areas` reader the branch at 12361 runs only
after successful exit and wait. It walks the still-intact private
directory from the end. For each 656 MiB mapping it requests a
[residency snapshot](https://man7.org/linux/man-pages/man2/mincore.2.html)
using [Linux AArch64 syscall 232](https://raw.githubusercontent.com/torvalds/linux/master/include/uapi/asm-generic/unistd.h).
The diagnostic requires 4 KiB pages. The 167,936-byte vector
at offset 0x90000 ends at 0xb9000. This lies after all 32,768
directory entries and before the guard at 1 MiB. The diagnostic
writes only residency bytes. The guest retains the low bit for
each page and emits counts per MiB. It does not retain memory
addresses or contents. Mapping or output errors end the request
before acknowledgement. On success the original cleanup at 12187
still visits the complete directory. See the
[packed checks](../tests/check_areas.py).

### Inheritance of unused record memory

The `channel-idle` experiment changes the inheritance of the private
1,284 MiB byte workspace only while it is idle. After the original
wait, directory cleanup, stack discard and both workspace discards,
12453–12458 request
[MADV_DONTFORK](https://man7.org/linux/man-pages/man2/madvise.2.html)
over the entire page-aligned map. Failure preserves the existing
inheritance. The next request uses the same
[address space](https://man7.org/linux/man-pages/man2/clone.2.html)
as its coordinator. The existing guard at 11533–11542 cancels
workspace substitution on any producer launch with a different
address space. No process may read the saved address as a key
pointer while the workspace is idle.

When the shared producer launch succeeds, only the parent can
reach 11553. At 12441–12447 the reader saves X1 and X2, asks for
MADV_DOFORK and restores both registers. The success path recovers
the workspace pointer from the private directory and marks it in
use before any initialization or publication. On failure 11569
releases all waiters onto the original query mapping. The hint
never applies to active key records, worker stacks, inputs or
the result table. The ordinary advice control requests DOFORK
twice. The two injected errors independently exercise the failed
exclusion and the failed restore. A retained mapping can hold old
bytes and is suitable only for one trusted client. See the
[packed checks](../tests/check_idle.py).

The [selected reader checks](../tests/check_selected.py) verify both
the direct CLI mapping and the session wrapper at instruction 4602.
The CLI executes the mapping syscall at that position. A session
branches to 12228, saves the link register on an aligned stack, calls
the mapping recorder at 12155 and returns to 4603 for the same error
check. [The layout check](../tests/check_layout.py) verifies the
branch targets, save and restore, and the syscall instruction for the
selected path. Each image must fail the opposite check.

### Bounded reuse of decoder scratch between requests

The experimental `channel-pool` process reserves eight private anonymous
mappings of 656 MiB at startup. This costs 5,248 MiB of address space
and can affect commit limits even when most pages remain untouched.
Reserve before reading any input so no address in a request's mapping
directory can refer to one of these mappings. At 12494–12508 each
success stores a pointer and advances by one slot. On any failure,
12509–12518 clear each previous pointer and unmap its range in reverse.
An unmap error aborts before any query. Otherwise the original mapping
wrapper at 12216 handles all requests. The control `channel-bulk` asks
for the same total in one operation. Linux can reject a single large
mapping under its [overcommit policy](https://docs.kernel.org/mm/overcommit-accounting.html).
All tests leave the guest policy and limits unchanged outside the
tested child.

The original one-map reader silently fell back on the Apple guest.
In the second version, eight requests succeeded but a private
worker still failed to start. The original split readers are archived
with the prefix `channel-split`. The diagnostic `channel-forktrace`
preserves the first failed clone's return value and syscall number.
The guest reported syscall 220 returning −12 (ENOMEM). The
[kernel's fork path](https://github.com/torvalds/linux/blob/v6.18/mm/mmap.c#L1649-L1671)
checks each charged virtual memory area against the
[memory policy](https://github.com/torvalds/linux/blob/v6.18/mm/util.c#L879-L889).
Adjacent requests can end up in one area. The
[fork check](../benchmarks/vm/pool_fork.sh) compares the largest
charged area and the reported flags in
[`smaps`](https://man7.org/linux/man-pages/man5/proc_pid_smaps.5.html)
for both sizes of reservation.

Instruction 12441 saves X9–X12. The private control block at +0x90000
holds an eight-byte cursor followed by eight pointers, beyond the
directory ending at +0x80040 and below the guard at +0x100000. Each
VM-sharing caller atomically reserves the next ordinal. A missing
pointer or an ordinal greater than seven takes the old path. After
all eight successful reservations and before any request, 12519–12524
apply MADV_WIPEONFORK to the directory page. The 72-byte directory
fits inside a single page at each supported page size. No other data
occupies that page. Then 12525–12536 apply MADV_DONTFORK to each
scratch area. The [advice calls](https://man7.org/linux/man-pages/man2/madvise.2.html)
leave shared-address-space readers unchanged. A child with a private
address space sees zero pointers and uses fresh scratch which goes
away on exit. Failure of either call rolls back all eight areas.
The first successful advice can still wipe an already empty directory.
No private worker can use a pointer to an excluded area.
The key workspace follows the force-discard control `channel-hard`.

After all successful waits and directory teardown the coordinator at
12465 clears the cursor and visits the used slots in reverse. Four
MADV_DONTNEED calls per used slot cover everything except three short
ranges starting at offsets 32, 160 and 288 MiB. Each retained range
has length zero, 1 or 4 MiB in `channel-reset`, `channel-brief` or
`channel-pool`, respectively. The corresponding upper bounds on
retained scratch are 0, 24 and 96 MiB. A failed discard exits before
acknowledgement. The existing stack and key workspace cleanup follows.

Only one trusted client may use a session. Retained bytes can include
data from previous requests. The dirty control overwrites **all** such
bytes with 0xff after each successful use. Also test a single available
slot, no reservation, a trap on checkout and a misaligned discard.
See [packed map checks](../tests/check_pool.py) and the
[process and answer checks](../benchmarks/vm/pool_check.sh).

### Combining the idle workspace with direct group offsets

The experimental `channel-next` retains the layout of `channel-idle`,
including both advice calls and the fallback on a failed restore.
The 51 instructions added to `direct-index-next` at 12155–12205
instead occupy 12459–12509. All 11 branches into that code and the
returns to the main reader move with it. No new mapping survives a
query. The direct offsets refer to the current request only. Both
the compact pair index and the prefetch use the existing ranges.

`channel-busy` requests inheritance on both transitions.
`channel-cancel` forces a failed restore. `channel-clash` forces
collisions in the pair index. See the
[instruction and branch checks](../tests/check_channel_next.py).
All four experiments have the same single-client restriction.

### A reusable shared log for grouped DISTINCT

In the experimental `channel-log` the first 40 bytes of the six MiB
control map have the same meaning as in `channel-idle`. Bytes 40–47
store one page-aligned address with a low bit marking use. The zero
words at 48–63 and the mapping directory at 64 remain untouched.
Instructions 12459–12470 attempt one 520 MiB shared anonymous mapping
before accepting requests. Only the query coordinator at 11341 can
borrow it. If it is missing or already marked, 12479–12481 restore
the ordinary request for a new mapping and its directory entry.
The shared mapping works across either producer launch mode.

Within the map [0, 8 MiB) includes all 2¹⁸ integer counter slots.
The remaining 512 MiB comprise 64 partitions of 8 MiB. A successful
exclusive reservation at 11123 transfers ownership of one complete
4096-byte block. Instructions 12482–12490 first zero its contents
in 64-byte steps from high to low. At 11130 the cursor still points
at its first byte. Subsequent pairs in that block bypass the clearing
loop. Both reduction paths ignore an unused zero counter address.
The fresh allocation counters in the ordinary 1 GiB table keep
previously used blocks outside the current scan. The separate barrier
and the original 8 MiB fallback still apply.

Only after every successful wait, directory teardown and stack discard
do instructions 12491–12501 clear the loan and remove the first 8 MiB
of backing store with
[MADV_REMOVE](https://man7.org/linux/man-pages/man2/madvise.2.html).
The next access to those pages sees zeros. Advice failure ends the
process without acknowledging the request. Old bytes in inactive
blocks can persist until exit. Restrict reuse to one trusted client.
The discard control `channel-punch` removes the full 520 MiB. The
`channel-wipe` control uses disposable mappings with the same
per-block clear. `channel-poison` fills all 512 MiB with 0xff before
its first command. See [layout tests](../tests/check_channel_log.py)
and [request checks](../benchmarks/vm/log_check.sh).

### Scalar page help across changing requests

`channel-lend` and `channel-pages` inherit the same private record
map and cleanup as `channel-next`. The scalar page path is identical
to `direct-lend` and `direct-pages`, moved to 12510–12578. The
branches at 12543 have different targets. The former allows one
helper, the latter up to three. No scratch pointers survive a request.
Helpers contribute to the owner's 64-bit subtotal at result slot +832.
As in the one-shot reader, the owner waits, checks
each exit and then adds that subtotal once. At 12574 it clears the
word before processing the next chunk. On failure, abandon the
entire session. No partial response is a valid answer.

The [instruction check](../tests/check_channel_lend.py) compares
both paths with the CLI and verifies both nonzero-subtotal controls.
Their branches at 12573 force a terminal error only after at least one
helper has won a new key. The [session test](../benchmarks/vm/channel_lend.sh)
requires the preceding reply to be intact and the following request
to have no reply. It also checks repeated and interleaved counts,
the same queries without parallelism, and late file errors.
