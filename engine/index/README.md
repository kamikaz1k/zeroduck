# Optional indexes for immutable local Parquet

The [MovieLens experiment](../../INDEX-PLAN.md) asks how much of a scan a small
index can avoid. Everything here is opt-in. The shipped SQL reader is unchanged.
See the [measurements](../../benchmarks/results/movielens/) and
[reproduction steps](../../benchmarks/movielens/README.md).

The index maps a signed INT32 value to places that contain it. The index holds
no counts, sums or precomputed query results. Each selected file goes through
the normal reader with the entire original predicate. A file or group can be
skipped only when its absence from a verified membership set rules out a hit.

The [paged R2 reader](../../benchmarks/remote_stream/README.md) carries these
membership bits into the streaming SQL engine. A pinned root locates sorted
key pages, a separate tree maps snapshot ordinals to exact Parquet ranges,
and a mandatory stream preserves groups without index coverage. The
ZeroLang planner accepts successive frames of bounds, bits and ranges
without resetting its transfer limits. SQL still checks the original filter.

## Local experiments with larger keys and file lists

The [TPC-H study](../../benchmarks/results/tpch/README.md) uses separate
Linux ARM64 ELFs. [Reproduction](../../benchmarks/tpch/README.md#check-the-index-reader)
and [the memory map](../MEMORY.md#experimental-signed-index-readers) cover
the signed INT64 capture, sorted backfill, masks, lists and SQL selectors.
The normal launcher has no new flag or dependency.

A trusted caller supplies the field, an eight-byte version token and the
pack path in a reserved argument. The token must identify the exact ordered
list of immutable files, field interpretation and verified coverage. A
token comparison alone cannot prove these conditions. The SQL path keeps
all input paths on a miss, detected error, incompatible predicate or stale
token. A corrupt entry bearing the expected token can still hide a hit.
Only use audited packs with immutable inputs.

## Select row groups from a pinned Iceberg snapshot

The [experimental planner](native-source.sh) binds the original SQL and
accepts one signed INT32 equality with count, sum or both. It checks the
snapshot descriptors and committed root, chooses physical slots, decides
whether to wait once for fresher coverage and plans coalesced data ranges.
The [read-only example](../../benchmarks/census/STUDY.md#read-a-pinned-version-with-sql)
uses a separate host catalog and transport. The planner and release SQL
reader are distinct Linux ARM64 executables. There is no Iceberg client
in the release executable. See the [protocol](../../INDEX-PROTOCOL.md)
and [verification scope](../../verification/README.md#secondary-index-sql-selection).

## Try it in the staged Linux ARM64 guest

Run these from `/tmp/ml32` after staging and validation. The guest has
the compiled baseline as `zero` and the binary key extractor as `extract`.
Paths in the manifest are relative to this working directory. Keep all inputs
immutable while they are in use.

```bash
cd /tmp/ml32
sha256sum u32/*.parquet > movies.list
catalog=/inputs/ml32/catalog.sh
bash "$catalog" refresh movies.list file-state movie_id
bash "$catalog" query movies.list file-state movie_id \
  'SELECT count(*),sum(rating_x2) FROM t WHERE movie_id = 123'
```

For multiple queries, omit the last argument and send one SQL statement per
line. Admission hashes the live files, validates the selected generation and
pins its path once for the stream. Repeat admission to see a newer snapshot.
Use `FROM t` for the admitted list. The [SQL subset](../sql/README.md) still
applies. The index is designed for single-table integer filters.

```bash
bash "$catalog" query movies.list file-state movie_id <<'SQL'
SELECT count(*),sum(rating_x2) FROM t WHERE movie_id IN (1,2,3)
SELECT count(*) FROM t WHERE movie_id = 123 AND rated_at >= 1451606400
SQL
```

For finer routing, supply the writer's row-group count for each occurrence,
in manifest order. The example uses the 32-file MovieLens layout verified by
the benchmark. The extractor checks the lengths against the Parquet footers.
Use a separate state directory for each variant.

```bash
awk '{print 8}' movies.list > movies.list.spans
INDEX_KIND=groups bash "$catalog" refresh movies.list group-state movie_id
INDEX_KIND=groups bash "$catalog" query movies.list group-state movie_id \
  'SELECT count(*),sum(rating_x2) FROM t WHERE movie_id = 123'
```

Use `INDEX_KIND=pages` in both commands to try page hints. The builder scans
each group once per bucket. This is substantially more work per refresh.
The per-file `files` mode needs no spans file. All three take a
`sha256sum` text list with two spaces between the lowercase digest and
an ASCII path per line. The scripts allow letters,
digits, dots, underscores, slashes and hyphens, with no leading hyphen.

## What runs where

- [source.sh](source.sh) and [page-source.sh](page-source.sh) select
  handwritten ZeroLang words and check the expected locations in the base
  reader. ZeroLang packs separate Linux ARM64 executables. No changes to the
  default build or SQL entry point are required.
- `build` folds text key/count segments. `segments` emits packed signed keys
  directly from the reader's group output. `fold` accepts the packed format.
  Each segment is a set. NULL keys are excluded because equality to an integer
  cannot match them. Unsorted keys are sign-flipped for a stable, two-pass
  radix sort. A repeated occurrence sets a different ordinal bit.
- `probe` accepts little-endian requests on stdin. Each request is one uint32
  key count followed by 16 signed int32 slots. It returns a 32-byte bitset,
  little-endian, with unused bytes zero. The benchmark driver can turn a
  bitset into ordered paths for DuckDB or ZeroDuck.
- `bound` looks up a necessary equality or up to 16 IN literals after the
  SQL binder has checked the input and normalized expressions. An indexed
  conjunct may narrow an AND. OR, unsupported terms, out-of-range values,
  missing coverage and empty masks retain the original paths. Scanning an
  empty mask preserves the reader's empty-set and NULL aggregate behavior.
- `groups` takes explicit masks from the trusted experiment driver. `grouped`
  derives them internally. A mask follows the descending group cursor of
  its own file occurrence. Both the owner and helpers use it after claiming
  work and checking ordinary statistics. `capped` limits workers to useful
  candidate groups, up to the original eight workers. One qualifying group
  per file allows exclusive owners.
- `paged` adds a one-byte tag per present key/group. A V1 Snappy predicate
  page starts in bucket `floor(8 × (remaining_rows − 1) / group_rows)`.
  Each bucket can contain multiple pages. During extraction, every matching
  page contributes its bucket bit. During a single-term lookup the reader
  can clear the corresponding selection bytes for an absent bucket. It
  still visits the page header. The normal path handles other formats and
  multi-term filters. This design deliberately permits extra work when pages
  collide. Every surviving row still needs the original predicate check.
- `cut` extracts one bucket. `pbuild` folds eight sized key frames per group.
  `one` and `cut-one` are single-owner writer experiments. The latter also
  emits the four-byte empty frame directly, saving a temporary file copy.
  `ONE_WRITER=1` selects these writers during publication.
- [catalog.sh](catalog.sh), [snapshot.sh](snapshot.sh) and [fine.sh](fine.sh)
  handle immutable files, hashes and publication. They pass SQL through to
  the reader unchanged. The experiment's Python and C programs prepare
  fixtures, check answers, instrument runs and transport requests.

## Wire formats

All fields are little-endian. Every catalog starts with four magic bytes,
a uint32 number of units, a uint32 record width in bytes, and a uint32 key
count. Records are sorted by signed key. A mask takes four bytes per block
of 32 units. Bit zero is the first file or group in physical order. An input
appearing twice gets two positions.

| Format | Unit | Record after the signed 32-bit key | After the records |
|---|---|---|---|
| ZDI1 | File or intermediate group | Membership mask | Nothing |
| ZDG1 | Group | Membership mask | One uint16 group count per occurrence |
| ZDP1 | Group | uint32 offset then membership mask | Tag stream then uint16 group counts |

ZDP1 offsets start at the beginning of the tag stream. Each positive group
in the key's mask consumes one byte, in increasing group order. Unioning
keys unions the corresponding bytes before applying the group filter.
The auxiliary ZDK1 format is the four-byte signature plus signed int32 keys.
A zero-length segment also represents an empty set. Each page frame instead
begins with a uint32 byte count that includes the four bytes of the count.

## Updating just one file

The streaming experiment adds two independent ZeroLang programs. They
exchange binary records with a trusted caller over stdin and stdout. Both
use little-endian fields. No long-running daemon or socket is installed.
They can be used independently of DuckDB. They are separate from the
generation-based CLI above.

**Capture membership during a write.** [ingest.hex](ingest.hex) takes an
already decoded, flat INT32 column, including optional validity. Supply one
complete file or group per frame. The frame is two unsigned 32-bit counts
followed by the column and validity bitmap.

| Field | Contract |
|---|---|
| Rows | 0 to 1,048,576 inclusive |
| Validity size | 0 for all valid, otherwise ceil(rows / 8) bytes |
| Values | Four bytes per row, including nulls |
| Validity | Least significant bit first, 1 for valid, starting at bit zero |
| Reply | uint32 byte count followed by a ZDK1 vector, including its magic |

The builder removes nulls, flips the sign bit, performs two stable 16-bit
radix passes, collapses duplicates and restores the sign. It refuses more
than 131,072 distinct non-null values. The input, scratch and counters fit
within a 9 MiB mapping. An empty frame produces the four-byte ZDK1 magic
with no keys. For a larger file use separate complete groups, each with
its own identity. Sending only the last chunk of a file as a complete
replacement would lose coverage. The alternative `keys` image reopens
one Parquet file using the existing reader and outputs the same sorted
segment **without** a length prefix. It uses the group reader's signed
key pass and skips the frequency sort.

**Pure compaction.** For complete inputs with key sets K₁, …, Kₙ, the set
of non-null keys in their concatenation is K₁ ∪ … ∪ Kₙ. Each key must
occur in some input, and each occurrence survives the concatenation.
The test removes the four-byte ZDK1 magic from each vector, concatenates
the remaining signed words and sends them as one all-valid frame to
`ingest`. The sorted output can cover the replacement file. The caller
must verify input versions and lineage, the indexed field and semantics,
and that all parents are complete. A row count check alone cannot establish
that. The existing length and distinct-key bounds still apply.

This works for the exact fixture rewrite. Never infer output row-group
or page positions from an unordered set. Recompute affected ranges
when boundaries change. Outputs that include new rows or key transforms
need fresh coverage. Keep them eligible for a scan until verified.

**Replace or probe a file version.** [delta.hex](delta.hex) maintains up
to 256 live vectors plus a private staging buffer. It reserves 131 MiB
of anonymous virtual address space, touching pages on demand. One process
owns one serialized command stream. When sharing the pipes, the caller
must serialize each complete request and reply. Always check exit status
and exact reply size.

| Operation | Request | Reply |
|---|---|---|
| Replace | uint32 17, uint32 segment bytes, uint64 token, 56 zero bytes, ZDK1 vector | Four uint64 words holding the token, key count, previous token and zero |
| Lookup | uint32 key count, uint32 occurrence count, 16 int32 key slots padded with zeros, then a uint64 token per occurrence | 32 bytes, one bit per occurrence in input order |

The low eight bits of each token select a slot. A token identifies one
immutable file version, column and interpretation for the lifetime of the
directory. Use a nonzero, strictly increasing unsigned version per slot.
Never recycle a token for a different file. A slot change is visible only
after checking the whole vector for magic, alignment, length and strictly
increasing signed keys. A zero byte replacement also denotes an empty
set and requires the caller to know that it is complete. Never use it to
signal an extraction failure.

The 1–256 query occurrences may repeat. Up to 16 terms are unioned. Unknown
or superseded identities are always selected. A file drop simply removes
its occurrence from the next snapshot. An older reader holding a different
version scans the old file if its slot has since been reused. Keep the
actual data pinned. This avoids a requirement for readers to wait for the
index. A zero-term lookup selects only unknown versions and is **not** a
full scan request. The benchmark bypasses the probe for unsupported filters
and keeps all paths on an empty result mask.

The directory is volatile. A crash requires a new empty directory and
replay of verified summaries. Until replay finishes, scans cover unknown
tokens. A caller with broken IPC must abandon that result, restart or
scan its complete pinned snapshot. This experiment gives both SQL
readers a common external router. Neither SQL CLI speaks the delta
protocol directly. The per-file search cost is linear in the number of
paths supplied. See the [lake design](../../INDEX-SCALE.md) for the
inverted, sharded lookup needed beyond that limit.

## Compressed dictionary input

The [large change benchmark](../../benchmarks/census/README.md) adds a
separate 1,412-byte `ingest-snappy` image. [snappy-source.sh](snappy-source.sh)
combines the existing ingestion loop and raw Snappy routine with a
[small input adapter](snappy.hex). It checks its two input versions. No
changes to the released SQL image or the original ingest protocol.

Send a stream of little-endian unsigned 32-bit pairs followed by the
payloads. Each pair gives the number of signed 32-bit dictionary values
(1 to 131,072) and the byte size of the following raw Snappy block (1 to
1,048,576). The encoded length must agree with four times the count.
The original dictionary page header stays outside the block. Each response
is a little-endian size followed by the original `ZDK1` vector of signed
unique values. The image reserves 9 MiB of anonymous working space.
The compressed input temporarily occupies the 4 MiB radix scratch area.
Output is decoded into the separate key area before the sort reuses that
scratch space. The decoder saves its link in the consumed header stack
slot at offset eight.

The caller is responsible for checking the immutable file identity,
signed physical type, dictionary page format and absence of plain data
pages. An incomplete dictionary cannot authorize skipping a group.
An unused dictionary entry adds a candidate at worst. Always apply the
original SQL predicate. The [checks](../../benchmarks/census/snappy_check.py)
cover relocations, protocol boundaries, signed ordering and decoding.
The existing local solver claims do not cover this additional image.

## Correctness boundary

One trusted writer maintains content-addressed partials and publishes a
complete generation through a same-filesystem rename of `current`. The
metadata binds the column, catalog digest and ordered input digests. Replacement
files get new identities. A cached partial is reused only if its digest
checks out. Interrupted builds may leave unused partials or generations.
An unchanged reader may continue to reference an old generation. Retain
that generation and its input files for as long as such readers exist.
There is no automatic garbage collection, multi-writer lock or fsync protocol.

A missing, corrupt, stale, differently ordered or incompatible generation
causes the CLI to scan the whole admitted list. A mismatch between a live
file and its *own manifest* rejects admission. The external replay tests a
second policy that maps still-valid content IDs to old ordinals and always
includes newly added files. The CLI uses the simpler whole-list fallback.
Neither policy serves a stale answer to avoid refresh work.

The data, writer, catalog store and manifests are trusted. The raw reader
accepts a pre-admitted locator and cannot authenticate that an arbitrary
mask belongs to a table. Hashes detect accidental changes under the stated
immutability assumption. Do not pass raw locators or masks from a client.
The eligible column must have the same signed INT32 interpretation across
the snapshot. There is no Iceberg metadata, delete-file handling, remote
range reader, S3 API, or general distributed snapshot protocol here.

The prototype supports 1–256 file occurrences and at most 256 total groups
in either fine-grained format. The normal reader's 131,072 distinct non-NULL
group key limit applies per extraction. The fold caps input at 2²⁴ key/unit
pairs, reserves a 1 GiB lazy anonymous arena, and has no spill path.
These limits and trusted inputs matter when interpreting the
[local proofs](../../benchmarks/results/movielens/proofs.json). They cover
selected operations on the packed instructions. They do not establish an
end-to-end proof of the parser, decoder, scheduler or publication protocol.

## Bounded posting pages for the Census experiment

The [Iceberg adapter](../../benchmarks/census/README.md#bounded-index-and-read-controls)
folds lists into ZDI1 masks for up to 256 groups at a time. A larger directory
maps bit ranges back to immutable files. A second ZDI1 level can map a key
to candidate blocks when their key ranges overlap. The adapter validates
the snapshot, file descriptors, compressed digests, signed key ordering,
record widths and page sizes. The reader rechecks the original SQL predicate.

[`cache.hex`](cache.hex) is a separate, hand-written Linux ARM64 image.
It holds up to 256 slots in one process. The default reader uses up to 64
and 4 MiB of decoded postings. Each page has a ZDI1 header followed by at
most 2,048 records, up to 73,744 bytes including the header. Commands and
responses use little-endian integers.

| Three 32-bit words | Following bytes | Reply |
|---|---|---|
| 1, empty slot, length | One validated page | 32-bit 1 |
| 2, loaded slot, 0 | None | 32-bit 2 |
| 3, signed key, count | One unsigned byte per loaded slot | One 32-byte zero-padded mask per slot in request order |

The host serializes exchanges, checks returned mask widths and discards
the stream after a broken reply. A cache key contains the compressed
page hash and group count. The immutable snapshot supplies the current
mapping from bits to live groups. A retired bit cannot acquire a new file.

The [ELF check and emulation](../../benchmarks/census/cache_verify.py)
cover the 656 executable bytes, Linux syscall allowlist, short transfers
and selected malformed frames. The 4,752-byte ELF separates headers from
code on different pages. [Independent property tests](../../benchmarks/census/test_cache.py)
exercise signed keys and all group widths. These checks do not prove
end-to-end SQL semantics or validate arbitrary input files.
