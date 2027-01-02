# Checking the Parquet readers with ZeroLang

**The proofs cover selected instructions. Whole-reader verification is still blocked.**
The [recorded run](../benchmarks/results/verification/results.json) used the
[0.17.0 release](https://github.com/vercel-labs/zerolang/releases/tag/v0.17.0)
and its [experimental prover](https://zerolang.ai/docs/prove). It targets Linux
AArch64, with Z3 5.1.0 and Bitwuzla 0.11.1 running on an Apple Silicon Mac.

The three earlier repacked files matched the [CLI](../benchmarks/results/goal/sample48-selection.json)
and [session](../benchmarks/results/goal/sample48-open-selection.json) benchmark
digests. The positional reader and the 0.14.1 packer are unchanged.
The [SQL executable](#sql-frontend-and-workers) has separate checks.
The [pairwise reduction study](reader/PAIRWISE.md) uses a pinned source
build from [ZeroLang PR #847](https://github.com/vercel-labs/zerolang/pull/847)
and leaves the 0.17.0 evidence intact.
The Python files here describe tests, reference results and proof obligations.
The readers execute the original hand-authored instructions.

## Partitioned spill and SQL width

The [native proof driver](native_proofs.py) repacks both deployed readers.
Z3 and Bitwuzla agreed on 34 conditions over 17 fragments, 148 bytes
and 78 concrete examples. The [receipt](../benchmarks/results/partitioned/native-proofs.json)
binds each to its image and instruction range. The deliberately wrong
owner after a failed exclusive store was refuted.

The claims cover partition slots, block length and offsets, progress on
positive short transfers, recovering the owner from the original hash,
pair-page bounds, chain byte progress, reducer staging, signed membership
table addresses and join term allocation. Preconditions include valid
input spans and sizes. They do **not** establish exclusive-store success,
publication order, allocator behavior, SQL equivalence, hash quality,
or safety of every input to the reader. [Instruction tests](../tests/sql/test_incremental.py)
and [physical three-engine controls](../benchmarks/results/partitioned/README.md)
exercise that wider behavior. Whole-reader verification remains open.

## Analytical SQL on pinned columns

The [ZQA1 checks](analytics_proofs.py) pack all three native images again
and match their deployed hashes. Z3 and Bitwuzla agreed on 82 conditions
in 41 instruction fragments. The [receipt](../benchmarks/results/partitioned/analytics-proofs.json)
also covers a negative test. Keeping just the first posting loses a group
when two keys contribute disjoint masks.

The wide-schema check covers one bit insertion for a slot in 1 through
63. It preserves all prior selections and leaves the reserved bit unchanged.
It assumes a valid slot. Tokenization and field lookup have separate tests.
The input layout reserves the relation slot and up to 32,768 active
fields. Separate contracts cover field page size, record width, and
the 16 MiB cursor budget for ordinary and wide records.
The frame alignment check ensures the decoded vectors start beyond the
last input byte. The vector-end fragment proves that allocating one column
advances the cursor by nine bytes per row before the independent native
arena check. Neither fragment proves the publisher or range verifier.
Another check proves the rounded byte count for a Boolean
page given its number of non-null rows. These rely on validated dimensions.

The external merge checks cover progress on a successful short read or
write, the final shorter input range, and rounding a disk allocation
without consuming bytes reserved for sorted runs. A separate check extracts
the join slice start and frame dimensions. They do not establish the
operating system's I/O behavior, exact-once delivery or sorted output.

The other properties cover two mask unions, one UTF-8 hash step each in the
writer and binder, adding two defined counts under a representability
premise, carry across two 64-bit words and advancing a short disk read.
The carry property covers addition modulo 2^128. The signed overflow
branch needs a separate check.

Four A02 fragments cover the three-valued reductions for NOT, AND and OR,
addition of operand scales for a decimal product, and the absolute
coefficient and exclusive 10^18 limit used in the magnitude check.
Truth values are already encoded as false, unknown and true. The scale
inputs are in 0…18. These proofs end before the decision to accept or
reject the result.

Three A09 fragments check the inner join. Both hash calculations choose
the same in-range bucket for a given 64-bit input. A new record's offset
fits in 32 bits if its header fits the allocated lookup area and the
base plus 68 MiB cannot wrap. Full key comparison, traversal, preservation
of duplicates, allocation checks and the handoff between inputs still
depend on the [join tests](../benchmarks/analytics/qa_join_guest.py).

Nine fragments check the source, end and spare space arithmetic used by
the vector copy, the label, hash and memo slot offsets, and the tag
separating long inline keys from process-local IDs. These contracts assume
the stated input bounds. The dispatch branch, the overlapping copy itself,
dictionary lifetime and merge depend on guarded execution and comparisons
with independent results.

Another fragment checks the unsigned subtraction used by text `IN`.
Only lengths 4…8 produce an offset at most four, and the second four-byte
read then ends at the string boundary. The [guarded comparisons](../tests/sql/analytics_keys.py)
exercise the dispatch, both loads, misses, repeated literals and NULLs.

The 312 bytes checked across 34 fragments and 212 concrete examples
leave the parser, date conversion, decimal rounding, complete expressions,
aggregates, ordering and distributed execution open.
The [SQL fixture and fault tests](../benchmarks/analytics/qualify.sh)
exercise those combinations on Linux ARM64.

## Local scatter and gather

The [S13 checks](scatter/README.md) cover 19 ZeroLang instruction fragments
in the worker and final merge images. Both solvers agreed on 42 conditions.
The separate TLA+ delivery model explored 604 distinct states with three
batches and two attempts. Seven intentionally broken policies produced
counterexamples. The executable tests exercise dropped results, a killed
worker, snapshot changes and disk spill. Neither the model nor the local
contracts verify recovery on independent machines.

The [S19 router](exchange.py) adds four local contracts for hash ownership,
bucket offsets and cursor arithmetic. [S18](relations.py) adds ten for
join multiplication, the two accumulators, second-cursor setup,
decimal conversion, binding two independent key columns and sizing the
product buffer. Both repack the actual executable and check its
digest first. The high-word product proof assumes two unsigned 32-bit
inputs. The low-word proof covers all 64-bit inputs. The tests also
exercise overflow and malformed streams. Z3 and Bitwuzla rejected
deliberately broken claims about routing and multiplication.
[Routing receipts](../benchmarks/results/scatter/exchange-proofs.json)
and [operator receipts](../benchmarks/results/scatter/relations-proofs.json)
cover instruction fragments only. SQL equivalence, the Python transport,
publication order and crash recovery require separate evidence.

The [S18 disk merge](disk_merge.py) adds ten local contracts for 64-bit
sums, frame ends, heap slots, child indices and output advances.
The [proof receipts](../benchmarks/results/scatter/disk-merge-proofs.json)
bind these to the packed 3,776-byte image. A deliberate eight-byte
cursor instead of sixteen fails the slot check. The contract assumes
valid entry bounds. It proves neither the heap invariant nor end-to-end
ordering and delivery. The [native tests](../benchmarks/scatter/test_external.py)
and [disk checks](../benchmarks/platforms/test_spill.py) exercise those cases.

The [two-input exchange model](scatter/README.md#two-input-exchange)
explored 10,576 states with three input tasks, two pinned versions and
two reducers. TLC exposed nine intentionally incorrect rules and found
a successful path after both a reader and reducer retry. The model
checks complete coverage even when a missing piece would be empty.
The [staging model](scatter/README.md#staged-merges) checks replacement
of task records with a verified total, delayed cleanup and restart on
the same pins after a lost intermediate result.

The separate [S12 recovery model](scatter/README.md#recovery-model) explored
200 states with four tasks and two owners. Seven deliberately broken
policies produced counterexamples. The [S14 and S12 R2 trials](../benchmarks/results/elastic/README.md)
ran separate VMs on one Mac. The saved receipts and protocol controls run
offline. The storage adapter, compression and replay implementation remain
outside the ZeroLang instruction proofs.

## Remote streaming and pin checks

[Packed overlays](../engine/sql/remote) · [Memory map](../engine/MEMORY.md#remote-index-to-streaming-sql) · [Reproduction](../benchmarks/remote_stream/README.md) · [Results](../benchmarks/results/remote_stream/README.md)

[The remote proof driver](remote_stream.py) checked 24 local instruction
sequences in the two packed ELFs. These include advancing the acknowledged
file count and carrying the file ordinal across range frames. The
[saved report](../benchmarks/results/remote_stream/proofs.json) binds
those fragments to their bytes, records 1,533 example cases and includes
a refuted wrong-ordinal control. The [layout test](../tests/sql/remote_layout.py)
checks the overlays and register lifetimes. The [emulated I/O tests](remote_io.py)
exercise partial transfers, interrupted and failed calls, bad closing
counts, missing EOF and acknowledgements on the actual reader. There are
[199 cases](../benchmarks/results/remote_stream/reader-io.json).

The publisher checks every observed key against its row group and reads
back the transposed index before issuing the receipt. Tests cover missing
or reordered pages, stale identifiers, wrong ranges, late corruption,
mandatory groups, out-of-order downloads, quotas and equality with
an independent full-table DuckDB query. A missing index bit could hide
a matching row even if every downloaded byte hashes correctly. This is
why admission checks coverage separately from page integrity.

The [distinct-object test](../benchmarks/remote_stream/distinct.py)
places one common key, 256 new keys and a nonmatching row in each file.
A full DuckDB scan and a direct calculation check the entire ordered
result independently. The host checks the digest again after reading
the CSV spool back. The [queue tests](../benchmarks/remote_stream/test_streaming.py)
force later ranges to finish first and reject damaged late responses.
[Offline negative controls](../benchmarks/remote_stream/test_report.py)
exercise the checks used for publishing dashboard measurements.

The [80 MB file model](../benchmarks/remote_stream/capacity.py) checks
every logical position against the expected template and every posting
against the decoded groups. Forced out-of-order page publication must
produce exactly the same root as serial publication. Concurrent write
failure must prevent a root from being returned. For metadata-only
planning, the [transport](../benchmarks/remote_stream/r2_stream_store.py)
rejects data access before making a request. The [CLI boundary checks](../benchmarks/remote_stream/check_limits.py)
compare a preview with actual R2 reads and require empty output when a
later frame, final merge or CSV write exceeds its allowance.

These checks leave the complete parser, decoder, OS, remote service,
transport, publisher and distributed publication protocol outside the
local proofs. The reader requires a trusted, immutable receipt.

## Streaming query execution

[Checks and reproduction](../benchmarks/stream/README.md) · [Results](../benchmarks/results/stream/README.md) · [Memory map](../engine/MEMORY.md#streaming-sql)

- The [layout test](../tests/sql/stream_layout.py) runs during the SQL
  build checks. It also checks the packed image and each instruction
  fragment against the saved [proof receipts](../benchmarks/results/stream/proofs.json).
- The [ZeroLang contracts](stream_proofs.py) cover 12 fragments with
  Z3 and Bitwuzla, including decrementing the path counter, parsing a
  decimal digit, masked slot addresses, adding counts **under no-overflow
  assumptions**, short I/O progress, limits on merge width and block size,
  truncating a ranked window and counting final pairs. A deliberately
  wrong merge that drops the second count is refuted. These are local
  instruction checks. They do not prove that the full reader always
  establishes the preconditions, preserves all rows or terminates.
- [Unicorn](stream_io.py) runs the packed ELF with modeled Linux calls.
  The [saved fault matrix](../benchmarks/results/stream/io.json) checks
  short reads and writes, retries after interruption, errors during
  input, scratch, sync and output, and file lengths against the
  diagnostics. Separate [native tests](../benchmarks/stream/check.sh)
  compare complete results with DuckDB, exercise real descriptor and
  filesystem limits, kill the waiting reader and retry the whole query.
  The caller must supply a stable list and discard output on nonzero exit.

## Signed keys and sparse file IDs

[Fourteen local instruction checks](index_wide.py) cover signed radix digits,
directory addresses, bounded list reads and temporary storage. Z3 and
Bitwuzla agreed on every condition in the [receipt](../benchmarks/results/tpch/wide-proof.json).
Both refuted a deliberately truncated radix digit.
[Emulated binding](index_window.py) checks exact slots, register restoration,
the [read trace](../benchmarks/results/tpch/window-reads.json) and scan
fallback on each short read. [Reproduction](../benchmarks/tpch/README.md#check-the-index-reader)
requires the local sample for emulation. The proofs are independent of it.
The caller must still verify coverage and bind the immutable version.

## Distributed index validation

The [validation plan](../INDEX-VALIDATION.md) separates independent
answer checks, protocol modelling, trace replay and deployment tests.
The [TLA+ pilot](retirement/README.md) includes two cleanup races, both
reproduced with the in-memory store. Its finite model and the ZeroLang
instruction contracts below cover different parts of the system.

## Secondary index creation

Run `.venv/bin/python verification/index_creation.py --save .build/census/index_creation.json`
after preparing the pinned builder and fold images. The [receipts](../benchmarks/results/census/index_creation.json)
bind 13 local contracts to those two guest executables. The new mask update
checks a variable slot, a single changed bit and preservation of the other
bytes. Z3 discharged 39 conditions. Bitwuzla agreed on all 37 eligible
conditions. A deliberately wrong overwrite rule was refuted. The independent
specification checks covered 1,204 concrete examples.

One rerun proved the real writer rule but failed to return the expected
counterexample for the false one. The temporary solver details were lost
and a direct replay succeeded, so the reason for that miss is unknown.
The negative test now supplies a reachable witness. With two groups,
mark the second bit of a byte containing `01`. Correct output is `11`.
The false rule gives `10` and silently loses the first group. The **positive**
contract still ranges over all admitted slots and initial bytes.

For both writer and SQL controls the script now checks the exact return
condition, solver input digest and two satisfiable results on the unweakened
query. A failure during a memory access cannot count as refuting the return
value. Five isolated runs reproduced the writer counterexample. Two full
runs produced identical proof summaries, including the new negative tests.
Both preserve all earlier positive contract and binary digests.

These are local contracts. They assume the stated input and memory bounds.
They do not prove that every caller establishes those bounds, or prove
decompression, loop termination, metadata, persistence, query planning or
complete SQL correctness. The [protocol checks](../INDEX-PROTOCOL.md) cover
different failure modes with tests and an independent full data audit.

## Whole SQL reader

[The whole-reader investigation](reader/README.md) separates the
executable layout, ZeroLang's instruction decoder, proof policy and
functional correctness. Version 0.17.0 still blocks an end-to-end proof.
The [small reproducer](reader/exit.hex) passes the ELF check and the
five instructions leading up to exit have a local proof. Extending that
proof through the exit syscall fails. The [count timing controls](../benchmarks/results/verification/aggregate/README.md)
show how much the unsupported vector operation matters in real queries.

## SQL frontend and workers

The [SQL report](../benchmarks/results/sql/release-proofs.json) binds
seven local obligations to **41 instruction positions** in the
57,008-byte executable. The two solvers agreed on 28 conditions including
precondition satisfiability. The specifications also passed 1,308
known-answer checks. Unicorn independently ran the same cases on the
packed instructions, completing 1,308 executions and 10,460 instruction
steps. These are separate from the earlier counts below.
PCs here start at [frontend.hex](../engine/sql/frontend.hex) word zero,
file byte 48,816. Endpoints are exclusive.

| Words | Local claim and assumptions |
|---|---|
| 352–366 | Classify any byte as ASCII letter or underscore, digit, or other. |
| 464–469 | Given one readable 16-byte token, return the token and text pointer. Advance by 16 bytes only if the low 32 bits of the kinds match. |
| 1977–1980 and 1995–1998 | Recognize exactly the masks for `OR k IS NULL` and `AND k IS NOT NULL`. For a defined key the first term gives the same answer as both terms. The first truth value must be 0 or 1. |
| 1985–1987 | Given valid 2,048-byte frame ends and an aligned end offset from 0x290 through 0x380, the copied end has the identical in-range offset in the new frame. |
| 2001–2006 | Accept exactly the 16 possible ends of a complete primary predicate array from one through 16 terms. Arithmetic is modulo 2⁶⁴. The frame address and its extent come from the launcher. |
| 2024–2033 | Given one readable 16-byte term, compare a defined INT64 value and the signed cutoff. Apply the mask and its AND/OR bit to the running result and move the record cursor by 16 bytes. |

Two negative controls allow a NULL key in the page simplifications.
Both obligations are then **refuted**. For example, `k IS NOT NULL OR
k IS NULL` accepts a missing key, but its first term alone rejects it.
The page checks and control transfers around the small proved fragments
are checked separately by [disassembly](../tests/sql/layout.py),
[worker emulation](../tests/sql/check_plans.py) and
[DuckDB comparisons](../tests/sql/check_queries.py). The proofs do not
cover the surrounding loops, the whole SQL grammar, concurrent insertion,
the Linux kernel or every input to the Parquet reader.

The **ELF check** asks whether the executable file respects the verifier's
layout and instruction restrictions. The SQL image has a read/execute
load segment and an explicit writable, non-executable stack. The standalone
check still fails at byte 976, where a reader constant sits among the
instructions. Declaring the whole file to be verified would be incorrect.
Whole-reader verification would also need a proof connecting the parser,
planner, decoder, data structures, workers and output under stated input
assumptions. An accepted layout alone would not establish that.

After [tool setup](#run-from-the-project-root), run

```sh
bash tests/sql/layout.sh
.venv/bin/python verification/sql.py --with-emulation
.venv/bin/python tests/sql/check_plans.py
# Optional additional worker trace with .build/real/hits/0.parquet
.venv/bin/python tests/sql/check_plans.py --real
```

Omit `--with-emulation` to run only the proof harness. It checks
source slices against the packed executable, saves
receipts and solver inputs in a fresh `.build/proof-sql-*` directory and
checks that the verifier still stops at the recorded standalone limitation.
The [first SQL image](../benchmarks/results/sql/proofs.json) and
[worker revision](../benchmarks/results/sql/worker-proofs.json) retain
their own digests. Their overlapping proof ranges are counted once here.

## SQL inner joins

The default [adaptive SQL reader](../benchmarks/results/adaptive/proof.json)
has **32 local proofs**. Both solvers agreed on 75 conditions. The
additional five cover radix buffer bounds, cursor advance, wide merge
records, sums and extrema. Three wrong specifications are refuted.
The [independent window model](adaptive_model.py) checks a prefix of
qualifying dimension rows. A successful attempt appends exactly its
window. Failure leaves the prefix unchanged. Its 11 obligations also
cover the pair-count sum bound and skipping a uniform radix digit.
[Four negative controls](../benchmarks/results/adaptive/model.json)
admit counterexamples. The model assumes stable input order, correct
selection, a well-formed histogram and valid aggregate bounds. It does
not establish that native code implements the model in all states.
The whole ELF check still fails at byte 976.

```sh
.venv/bin/python -B workspace/check.py adaptive model-adaptive adaptive-paths adaptive-boundaries
```

The earlier [sparse SQL reader](../benchmarks/results/sql-compact/checks/sparse-proof.json)
has **27 local join proofs**. It repeats the original 24 below, adds
wraparound for the generic and defined-page probes and checks the
four-byte group-reference index for an aligned, biased build offset.
Both probes assume a cursor inside the 4 MiB table. These checks do
not establish the caller invariants or prove whole-query equivalence.
[Worker traces](../tests/sql/check_join_worker.py) and the
[transformation suite](../tests/sql/join_transforms.py) exercise those
boundaries. The standalone ELF verifier still stops at byte 976.
The workspace checks the three earlier buffer slices separately by byte
identity. Run `.venv/bin/python -B workspace/check.py sparse images`.

The original [join harness](joins.py) binds **24 local proofs** to 80 instruction
positions in each [join layout](../engine/MEMORY.md#sql-join-extension).
Z3 and Bitwuzla agreed on 59 conditions, including satisfiable premises.
The [shared reader results](../benchmarks/results/sql-compact/checks/shared-proof.json) also cover
2,063 known answers and the same 2,063 independent ARM64 executions with 12,555
instruction steps. The [offline audit](../benchmarks/sql/joins/compact.py)
checks the instruction and specification hashes against the
[buffered reader](../benchmarks/results/sql-promotion/proofs.json). The
seven earlier SQL slices stay at the same addresses. A matching slice preserves its local claim.
Every caller still has to establish the premises.

Three [additional local proofs](../benchmarks/results/sql-compact/checks/shared-buffer.json)
on the same image cover eight conditions. They check selection
of shared work for 1–16 files, the append address given a prefix shorter
than 32 KiB and a nonwrapping 64 KiB area, and advancement over one
guarded short literal in the shared Snappy decoder. Each compact build has
**27 join-related claims** and seven earlier frontend claims. This
does not prove the entire decoder, output loop, worker protocol or ELF.

On 1 January the `text` image reproduced both sets of results. After
substituting the new image hash and reader name, both reports matched
the archived `shared` reports exactly. The first buffer run returned
`UNKNOWN` when Bitwuzla timed out on the append fragment. A complete
rerun with the same inputs and timeout passed all eight conditions.
The workspace also checks that the original proven slices still match
the new image byte for byte. The new text and Zstandard loops have
separate layout, emulator and differential tests. These local join
proofs do not establish their correctness.

The earlier [isolation check](../benchmarks/sql/joins/check_isolation.sh) replaces
every instruction changed between the bounded and buffered builds with an error exit.
Both fresh runs first require that a self-join fails on this diagnostic
and succeeds on the two real readers. Producing every expected single-table
result in both directions gives evidence about those 32 statements only.

Word ranges are half-open and use the buffered source numbering.
`j` starts at file byte 57,008 and `k` at 61,104. In compact builds the
[offset table](../tests/sql/kernel_offsets.py) locates the retained kernel
words. The prover checks that each fragment is contiguous and proves
the bytes at its actual file offset. A separate [structural check](../tests/sql/compact_layout.py)
follows both control flows, comparing both sides of conditions, call
continuations and literal data. This assumes each return follows the
calling convention. An error inside a reused helper can now reap workers
before exiting with status 2. The join-specific error paths stay local.

| Words | Local claim |
|---|---|
| j760–763 | For 1–65,535 files the argument count and stack allocation cover all slots and the trailing NULL, with at most eight bytes of padding. |
| j792–796 | With an 80-byte readable context, the formatter skips the group field exactly for a scalar result. |
| k1950–1951, k2963–2964 | The serial and parallel defaults each set the output cap to the largest unsigned word. |
| k2163–2165 | With that default, all counts from zero through 131,073 survive clipping. The extra row is the separate NULL group. |
| k4817–4819, k4858–4860 | Starting at an aligned slot in appropriately sized, nonwrapping tables, both address conversions preserve its ordinal, relative alignment and bounds. |
| k4832–4834, k4835–4836 | The low words of the row count and defined-value count each add the bucket count times dimension multiplicity modulo 2⁶⁴. |
| k4840–4842 | A two-word addition propagates the unsigned low-word carry to the high word, modulo 2¹²⁸. |
| k4842–4847 | With a readable 56-byte record the two output extrema are the signed minimum and maximum across the two inputs. |
| k4864–4868 | Advancing an aligned 16-byte probe in a 4 MiB build hash wraps precisely at the final slot and stays in bounds. |
| k4945–4947 | A valid compact dimension record addresses its 64-byte worker slot within the first 8 MiB, irrespective of the high validity word. |
| k5034–5038 | Each signed key updates the two signed endpoints correctly. |
| k5040–5042 | For ordered signed endpoints, the inclusive span is zero exactly for the full 2⁶⁴ domain. Checking for a span from 1 through 131,072 agrees with comparing the nonnegative distance with 131,072. |
| k5052–5059 | For a readable plan and a writable 64-byte slot, starting another file preserves every byte of a nonempty slot. With zero rows, only the two extrema and the weight are initialized. |
| k5085–5093, k5101–5104 | On a signed interval of length 1–131,072 with a representable upper endpoint, the unsigned offset test agrees with signed interval membership. The filtered version also applies the signed comparison mask. |
| k5153–5165 | For a 0/1 indicator combining match and validity, one scalar update advances the defined count, sign-extended wide sum and signed extrema, using modular arithmetic. |
| k5232–5236 | The 16-byte attribute probe wraps within its separate 4 MiB table. |
| k5242–5245 | For a group number below 131,072 and Boolean validity, the record packs a biased 16-byte offset in the low word and validity in the high word. |
| k5252–5254 | Converting a valid biased record offset yields the biased reference to the same 64-byte slot, nonzero and below 8 MiB. |
| k5349–5351 | Given the end of a valid list of up to 131,072 occupied pointers, rewind by exactly eight bytes per entry, at most 1 MiB, and set the scalar mark to one. |
| k5352–5354 | For an occupied key in range, its signed distance from the minimum indexes a complete four-byte reference in the 512 KiB table. |

The two table address conversions use `x30` as the worker table base.
The join emulator sets it to that address and checks that each conversion
falls through after two instructions without touching data memory.

For the worker restart proof the only writable buffer is 64 bytes.
Its first five words stay unchanged, and the postconditions specify
the last three individually. These eight equalities cover every byte.
The original quantified frame condition passed Z3 but was ineligible
for two Bitwuzla checks. Explicit words allowed both solvers to check
both paths. The reader bytes stayed identical.

All three deliberately false claims were **refuted**. Removing the carry,
omitting wraparound, or restoring the old 131,072-row cap admits a
counterexample. For the last one the solver chose exactly the 131,073
rows that failed the [full-table regression](../FIXED.md).
The false carry claim initially [timed out](../benchmarks/results/sql-compact/checks/shared-timeout.json).
The [retry](../benchmarks/results/sql-compact/checks/shared-refutation.json)
refuted it with the same instruction, specification, hint and verification
condition hashes. An unknown result never counts as a pass.

These fragments do not prove the overflow branches, the entire weighted
128-bit multiplication, the correspondence between parsed columns and
file contents, hash termination, completeness of the attribute map or
worker synchronization. The ELF probe still stops at inline data at
byte 976. Use trusted Parquet files.

```sh
bash tests/sql/layout.sh
for layout in text shared decoder; do
  reader=".build/zeroduck-$layout"
  for check in plans range attributes worker; do
    .venv/bin/python "tests/sql/check_join_$check.py" --reader "$reader"
  done
  .venv/bin/python benchmarks/sql/joins/profile/emulate.py --reader "$reader"
  .venv/bin/python verification/joins.py "--$layout" --with-emulation --out ".build/$layout-proof.json"
  .venv/bin/python benchmarks/sql/joins/profile/prove.py "$reader" ".build/$layout-buffer.json"
done
```

## What passed

Across [the original run](../benchmarks/results/verification/results.json)
and [the follow-up](../benchmarks/results/verification/fastpaths/results.json),
**32 specifications produced 34 `PROVED` receipts**. Both standalone
kernels ran under two profiles. Several lengths of the same byte comparison
also have separate specifications. The reader ranges shared by all three
images cover **197 distinct instruction positions in 21 ranges**. Another
seven positions are specific to the experimental CLI.

The two runs checked 263 proof conditions, including 144 memory conditions.
All 34 sets of input assumptions have solutions. The solvers refuted 13
deliberately wrong specifications. Separately, 4,957 concrete examples
passed the specification evaluator and Unicorn ran 8,966 executions.
These counts overlap in purpose. They do not measure the fraction of SQL
semantics proved.

A proof might establish what an instruction sequence does given a valid
buffer and index. A whole-reader proof has to show how every call gets
that buffer and index, what happens on error, and how the threads combine
their answers. The [executable check](#what-is-still-open) is an earlier
step that checks how the program can be loaded and entered.

### Original checks

| Check | Result |
| --- | --- |
| Whole standalone kernels | Both passed `verify-leaf`, `run-leaf` and functional proofs. Each also passed with explicit SMT memory checks. |
| Reader code | 14 ranges containing 141 instructions identical in all three readers. Two additional ranges contain seven instructions in `direct-index-next`. |
| Proofs | 25 specifications and 27 `PROVED` receipts. 215 proof conditions, including 123 memory conditions, plus 27 satisfiable input domains. |
| Second solver | Bitwuzla agreed on all 205 eligible solver queries. ZeroLang classified 45 as ineligible. The totals include solver queries for reductions and retries. |
| Concrete checks | 2,722 known answers passed `spec-eval`, including the 189 also checked with ZeroLang's leaf emulator. |
| Negative controls | All eight wrong specifications were refuted. The runner also rejects impossible preconditions, missing invariants, missing termination measures, unsolved output and damaged receipts. |

See the [readable specifications](../benchmarks/results/verification/specifications.txt),
[raw receipts](../benchmarks/results/verification/receipts.jsonl) and
[control results](../benchmarks/results/verification/controls.jsonl).
A receipt records a solver verdict for specific code, inputs and conditions.
It relies on ZeroLang's decoding and translation to SMT. Both solvers use
that same translation.

### Counting and literal search

The [additional contracts](fastpaths/contracts.py) cover seven shared
ranges containing 56 instructions. The table uses inclusive PCs.
Read the [specifications](../benchmarks/results/verification/fastpaths/specifications.txt),
[receipts and counterexamples](../benchmarks/results/verification/fastpaths/receipts.jsonl)
or [executable examples](fastpaths/examples.py) for details.

| PCs | Property and assumptions |
| --- | --- |
| 9039–9051 | Given a decoded header, test the run length and available byte, read the dictionary ID when possible and compute the incremented bin value for an in-range ID. The bin array spans 2,048 bytes. |
| 9081–9083 | Write exactly the selected eight-byte bin, leave the rest unchanged and subtract the run length. Requires an index below 256 and a positive run no longer than the remaining rows. |
| 9255–9269 | With a 256-byte flag array, consume a valid run and in counting mode add `flags[id] × length`. Check the specified registers for invalid, packed and truncated inputs too. |
| 9507–9511 | Given a nonzero 64-bit mask with four bits per position, advance just past the first surviving position. The base has room for 16 more bytes. |
| 11869–11874 and 11894–11899 | With the cursor at or before the last legal window and no address overflow, the next cursor is `min(cursor + width, last)` for widths 16 and 32. |
| 4846–4853 | The suffix loop terminates at the literal’s first NUL, an unequal byte or the end of the input. All earlier bytes match. Both spans fit in 32 bits and the nonempty literal buffer ends in NUL. |

The header checks assume at most 2²⁴ remaining rows and at most 256
dictionary entries. Counts use 64-bit modular arithmetic. The proofs
do not establish that the vector code built the correct mask or that
the caller takes the right branch for every exit. The added 4,288
emulator executions include 360 connected run-to-bin tests and 1,333
connected substring searches. These go through actual branch targets.

The [runner](fastpaths/verify.py) obtained a second solver's agreement on
54 queries. One more was ineligible for the integrated cross-check.
For the suffix loop, Z3 exceeded ZeroLang's built-in 60-second limit.
Bitwuzla completed the proof. The runner then verified the digests of
all 21 original solver inputs and ran Z3 directly with a 240-second
limit per query. Both solvers agreed on satisfiability for the input
assumptions and on all 20 remaining conditions. A timeout fails this check.

## What the specifications say

PC numbers are four-byte instruction indices starting at ELF entry. Ranges
are **inclusive** in this table. The [definitions](specs.py) and JSON use
an exclusive end. The harness checks code digests, checks the copies of
shared ranges and passes the original hex source with byte offsets to ZeroLang.

| Source or PCs | Property and preconditions |
| --- | --- |
| [footer](../kernels/footer.hex) | For 0–4,096 bytes, check the 12-byte minimum, both PAR1 markers and the unsigned little-endian length. Return the bounded length or zero. |
| [count_ge](../kernels/count_ge.hex) | For 0–4,096 bytes, use the first complete i64 as the cutoff and count subsequent complete words at least that large using signed order. Ignore a partial tail. Prove termination. |
| 18–33 | With at least 12 bytes and the marker seed in x3, compute the checked metadata offset, enforcing a nonzero length. Track scratch outputs on malformed headers. |
| 76–89 | Compact Protocol varint decoding, consumed bytes, shift, termination and bounds through eight groups. On truncation or eight continuation bytes, shift equals seven times bytes consumed. A terminal byte leaves shift seven lower. |
| 961–965 and 967–971 | Signed comparison masks for greater, equal and less. In the nullable path an incoming validity bit of zero excludes the row. |
| 973–988 | Exact field name versus a NUL-terminated argument. Both buffer lengths fit in 32 bits and the argument ends in NUL. Includes an empty name and early termination. |
| 1339–1350 | Bounded Snappy little-endian read for widths 1–4. Insufficient input leaves the cursor and width unchanged. |
| 1718–1725, 3069–3074, 9480–9485 | Signed min/max, count and two-word sum update, merge of extrema and sum, and recombination of lower and upper 32-bit subtotals. Count wraps modulo 2⁶⁴ and the sum modulo 2¹²⁸. |
| 6887–6893 | Skipping eight unselected rows advances the value cursor by eight bytes per defined row. Each validity byte is 0 or 1 and the cursor has room to advance. |
| 9342–9352 | Dictionary index bounds, replace/AND/OR on one mask byte, population update and write footprint. On an invalid index the output and counter stay unchanged. |
| 5413–5421, 10563–10573, 10143–10157 | Equality of equal-length keys against a length-prefixed record. Scalar for 0–7 bytes, overlapping words for 8–15, backward SIMD blocks through 1 MiB. No padding assumed. |
| 12192–12195 and 12185–12187 in [the experimental CLI](../experiments/direct-index-next.hex) | Preserve the 12-bit tag, pack a 20-bit one-based distance and reload the two words of an in-range 16-byte record. Requires alignment of the relative distance and a nonzero representable index. |

### Why some of the proofs work

* **Loops.** The automatic contract inference tool could bound the footer
  result to 0–4,084 but could not infer a finite trip count for the signed
  counter at byte 24. The explicit invariant relates the running count to
  a fold over complete words. Remaining bytes strictly decrease on each
  back edge. A record holds at most 511 values after its cutoff.
* **Long keys.** The SIMD loop compares 16 bytes at a time from the end,
  then clamps the start of the last block to zero. The invariant tracks an
  arbitrary block starting at zero or at a multiple of 16 bytes back from
  the end. Success implies equality for any such block. Failure identifies
  a block containing a mismatch. The blocks cover the entire key even
  when the first two overlap.
* **Index size.** Distance 1,048,576 would truncate to the empty-slot
  marker. Relaxing the bound by one produced a solver counterexample.
  The producer caps a partition at 8 MiB, or 524,288 records. The reducer
  switches to replay at that cap. The [layout checks](images.py) inspect
  those branch sites separately. Producer synchronization remains an
  assumption of the reload proof.

## What is still open

**The ELF check refused all three images.** ELF stands for Executable and
Linkable Format. Linux uses its program headers to load the executable,
set memory permissions and find the entry point. Each ELF has one read/execute
`PT_LOAD` segment and no `PT_GNU_STACK` declaration. ZeroLang's
[ELF verifier](https://zerolang.ai/docs/cli/verifier-and-catalog) stops at
file offset 64 with `elf-stack`. Its CLI requires a project, so the
header probe supplies one with no claimed routine ranges. Adding a
non-executable stack declaration to a future revision would address this
first finding. It would still need an accurate map of code, data, entry
points and allowed branches.

In the Apple Linux guest, [the observed session reader](../benchmarks/results/verification/stack.txt)
had `r-xp` code and an `rw-p` stack. Those [mapping permissions](https://man7.org/linux/man-pages/man5/proc_pid_maps.5.html)
describe one running process. They do not supply the missing ELF declaration
or establish how other kernels will map these files.

**The eight-row SIMD aggregate has a decoder gap.** ZeroLang 0.17.0
refuses `uaddlp v5.4h, v4.8b` at PC 9409, 48 bytes into the attempted
range starting at PC 9397. The [probe](controls.py) saves the refusal.
On the [PR build](reader/PAIRWISE.md), those same 89 instructions
reach `sshll v4.8h, v4.8b, #0` at PC 9412, byte 60. The local count
proof now covers the original pair of instructions.
The arithmetic that merges the vector subtotals has its own proof.
The complete aggregate remains covered by execution tests.

**Calls and branches need their own evidence.** A fragment proof assumes
valid, nonwrapping input spans and the specified register state. It checks
the postcondition on the declared exits as a group. It cannot tell us
which exit the caller should take or prove that all callers establish
those assumptions. `--smt-only` skips the standalone leaf ABI gate.
The register witnesses for complete word count, buffer sizes and block
index use scratch registers whose incoming values the instructions never
consume. The independent tests vary those registers.

The [Unicorn tests](emulate.py) ran **4,678 executions** with byte-level
access checks. They include 773 connected key comparisons through the
actual length check and branches, including a 1 MiB key, plus 288 SIMD
aggregate examples covering all 256 masks, tails, and nullable fallback.
The normal [CLI tests](../tests/check_selected.py) passed and the four
[session replies](../tests/check_session_example.py) matched DuckDB 2.0.1.
There is no end-to-end proof of SQL equivalence, malformed input handling,
the entire decompressor, floating point, thread scheduling, atomics,
syscalls, or safety for untrusted files. Keep the trusted-input restriction.

## Run from the project root

Use the [project Python environment](../README.md#recreate-the-local-tools)
and install Z3 on an absolute directory of your PATH outside the project.
The setup command uses GitHub CLI and uv to install the
[checksum-pinned tools](toolchain.py) under `.tools/`. On Apple Silicon,
the macOS Bitwuzla binary also uses GMP and MPFR. With Homebrew these
dependencies are available via `brew install z3 gmp mpfr`. If MPFR is in
a separate library directory, give the setup command `--mpfr-dir DIR`.
The saved run used the existing MPFR library from Anaconda.

```sh
.venv/bin/python verification/toolchain.py
bash tests/verify.sh
# Additional dictionary and search checks, including the independent emulator
.venv/bin/python verification/fastpaths/verify.py --with-emulation
```

The default command always runs the layout checks and reports the
known ELF refusal separately. It requires fresh proofs, checks the
receipt and solver input digests, tests all known answers and runs the
negative controls. A timeout, unknown result, missing solver or emitted
query without a proof fails the run. Each run prints a fresh directory
under `.build/proofs/` with the input specifications, hints, cases,
formatted text, SMT-LIB files, JSON receipts and diagnostics.

Options for `bash tests/verify.sh` follow. The separate fast path runner
accepts `--with-emulation` and requires both solvers.

| Command | When to use it |
| --- | --- |
| `bash tests/verify.sh --with-emulation` | Add the independent Unicorn checks. This produced the saved run. Unicorn needs JIT memory permission on macOS. |
| `bash tests/verify.sh --emulate-only` | Run those checks separately with no solver required. |
| `bash tests/verify.sh --z3-only` | Omit the second solver. Setup accepts the same option. The [second run](../benchmarks/results/verification/z3-only.json) generated the same 27 condition-set digests. |
| `bash tests/verify.sh --require-elf` | Require the ELF gate first. This exits nonzero on the three current readers. |

To reproduce the optional runtime observation with the existing Apple Linux VM running, use

```sh
benchmarks/vm/guests.sh apple bash -c "$(cat verification/inspect-stack.sh)"
```

The next high-value work is to verify the boundaries between blocks.
Start with the caller that establishes the cursor and length for the
Compact Protocol decoder, then prove how a failed decode propagates.
Keep comparing full query results against DuckDB as those checks expand.

## Secondary-index SQL selection

Run `.venv/bin/python verification/index_protocol.py --save .build/census/index_protocol.json`.
The [receipts](../benchmarks/results/census/index_protocol.json) bind to the
entire packed experimental SQL planner image. Ten local contracts covering
1,389 executable spec examples passed 22 proof conditions. Z3 and Bitwuzla
agreed on all 22. The combined membership decision includes its branches,
the retired-file override and hit accounting for the delay heuristic. A
negative control drops the mandatory flag and was refuted. These proofs
assume valid frame inputs, including slots below 64 and an admitted byte
increment. They do not prove the network, lineage, SQL parser or complete
reader. See [protocol tests and limits](../INDEX-PROTOCOL.md#protocol-evidence).

## Publication protocol model

Run `.venv/bin/python verification/index_publication.py --save .build/census/index_publication.json`.
The [14 results](../benchmarks/results/census/index_publication.json) are
SMT checks on an **abstract** state machine, separate from the ZeroLang
instruction proofs. Z3 and Bitwuzla each establish the initial condition,
preservation over one arbitrary transition and the single-group coverage
property by ruling out counterexamples. Four reachable paths rule out an
empty model. Seven deliberately broken rules produce counterexamples.
For example, checking ownership on a separate object allows a stale seal.

The model assumes immutable data and distinct identifiers, valid work
receipts and a storage service that enforces conditional writes atomically.
It says nothing about availability or how quickly a root appears.
[Implementation exploration](../benchmarks/census/test_publication.py)
and the [protocol notes](../INDEX-PROTOCOL.md#the-stale-writer-race)
connect these obligations to the actual code. The catalog, Python adapter,
storage service and complete SQL engine remain outside the proof.

## A lost catalog reply

Run `.venv/bin/python verification/index_catalog.py --save .build/census/index_catalog.json`.
The [model](index_catalog.py) orders one conditional write, one successful
rival and one read. Either writer can be absent. It also allows the first
write to reach storage after the read. It assumes a linearizable catalog,
unique immutable metadata locations and reliable definite replies.
[Z3 and Bitwuzla](../benchmarks/results/census/index_catalog.json) agreed
on four safety checks, six reachable outcomes and six counterexamples
to broken rules. A different head is consistent with both acceptance
and rejection. An unchanged head is consistent with later delivery.

The [adapter tests](../benchmarks/census/test_catalog_ack.py) independently
exercise the actual conditional write and its retry policy. The model does
not execute the adapter, verify R2 or guarantee that a lost operation will
eventually be resolved. No cryptographic property is assumed beyond
distinct opaque names for distinct writes.

## Reconciling a sequence of changes

Run `.venv/bin/python verification/index_lineage.py --save .build/census/index_lineage.json`.
For a single immutable file path, the [model](index_lineage.py) relates
the checkpoint inventory to the current inventory by induction. An
addition or retirement can reverse a previous operation. When two
operations cancel, retain the last direction and descriptor so that the
next operation still has to be valid. The initial and inductive checks
cover conservative membership for one arbitrary group. Four reachability
queries and six broken rules check that the assumptions have teeth.
[Both solvers agreed](../benchmarks/results/census/index_lineage.json).

The first change for a path must come from a valid catalog. The model
assumes immutable identity, complete original postings, disjoint changes
within a commit and independent paths. It omits parsing and resource
bounds. [Tests of the actual reducer](../benchmarks/census/test_protocol.py)
check all 16 follow-up action and identity classes for previously touched
paths and a finite enumeration of 4,096 multi-file histories.

## Skipping old manifests

Run `.venv/bin/python verification/index_manifests.py --save .build/census/index_manifests.json`.
For a pinned snapshot, the [model](index_manifests.py) considers one
manifest among arbitrary other contributions to a live inventory.
Omitting an older data manifest with known zero additions and existing
files preserves the live set and current removals. A mask represents an
arbitrary slice of file identities. It says nothing about the binary
representation of manifests on disk.

[Both solvers](../benchmarks/results/census/index_manifests.json) rejected
two safety violations, admitted three examples and found counterexamples
for six broken rules or assumptions. One example contains a live file
with zero rows. Another shows why unknown counters cannot mean zero.
This assumes truthful counters and snapshot identity. A lying catalog
can hide a file. The [adapter tests](../benchmarks/census/test_manifests.py)
exercise the actual predicate on 16,000 combinations of three entries,
partial counts, current versus historical origin and data versus delete
manifests. The [read-only check](../benchmarks/results/census/inventory-r2.json)
opened all 158 manifests it proposed to skip on one R2 version.

## Membership across word boundaries

Run `.venv/bin/python verification/index_membership.py --save .build/census/index_membership.json`.
The [format checks](../benchmarks/results/census/index_membership.json) link
the writer's byte-level postcondition, a merger reading words of 32 bits and
a native selector reading words of 64 bits. Both solvers verified three
implications over arbitrary 256-bit posting contents and two arbitrary
positions. Marking a slot preserves every other bit. Both word views read
the requested bit. A reversed byte and two wrong word boundaries each
produced counterexamples.

This is an SMT model of little-endian layout. The local machine proofs
above cover the actual mark and selection instructions separately.
[The guest round trip](../benchmarks/census/test_membership.py) also
builds the dictionaries, tests all 256 positions, recovers 204 surviving
groups, folds them into a new block and checks both blocks against the
original independent sets. Its [480,240 decisions](../benchmarks/results/census/slot-roundtrip.json)
include negative keys, signed extremes, missing keys, forced scans and
retired groups. Using a 32-bit offset in a 64-bit word changed 448
decisions. The test stops at SQL selection. The real data tests execute
the final aggregates.

## Reusing subdirectories

Run `.venv/bin/python verification/index_regions.py --save .build/census/index_regions.json`.
The [regional model](index_regions.py) fixes one predicate and an arbitrary
64-slot slice of one region. A matching ordered set of partition IDs and
immutable child identities implies unchanged physical membership. A
different generation requires a fresh header. The model includes mandatory
scans and stale positive postings. When a routed piece is missing, invalid
or over budget, no partial result may be accepted. The proof assumes
conservative upstream routing and complete postings or a mandatory scan
for every matching live group.

The second check covers the lower bound in [the writer](../benchmarks/census/ice_lists.py).
A list header needs ten integers and a 64-character digest. Each entry
represents at most 64 file slices, and an indexed entry draws from at
most 256 group positions. Within the input bounds, the arithmetic cannot
reject a fitting header on this basis. A mandatory scan packet may cover
more than 256 groups. The checker excludes such groups from the stripe
bound. No claim is made that passing the check guarantees a fit.

[Z3 and Bitwuzla](../benchmarks/results/census/index_regions.json) checked two
safety claims, four reachable examples and seven intentionally broken
rules. These include reusing a header based on length, accepting a missing
piece as empty and counting a 4,096-group mandatory file as sixteen stripes.
The models abstract the implementation. [Guest tests](../benchmarks/census/test_lists.py)
exercise the concrete packing, checksums, selective reads, interrupted
writes and warm repeats. The split format reuses the existing ZeroLang
posting and range operations.
