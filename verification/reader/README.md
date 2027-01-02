# What stops a whole-reader proof?

**ZeroDuck SQL has local proofs. An end-to-end proof is blocked in
ZeroLang 0.17.0.** The [report](../../benchmarks/results/verification/reader.json)
records `whole_reader_proved: false`. A user should still supply trusted
files. In this historical study “release” means the
[57,008-byte single-table reader](../../benchmarks/results/sizes/README.md).
The [shared and text SQL readers](../../engine/sql/README.md#implementation-and-checks)
are distinct 74,204-byte ELFs. The [shared receipt](../../benchmarks/results/sql-compact/checks/shared-proof.json)
and the [text rerun](../README.md#sql-inner-joins) both report the same
ELF refusal at byte 976. The [74,672-byte sparse reader](../../benchmarks/results/sql-compact/checks/sparse-proof.json)
and the [79,216-byte adaptive reader](../../benchmarks/results/adaptive/proof.json)
reach that same refusal. The separate-layout experiments
and pairwise decoding results below apply to the earlier image only.

**Update for [ZeroLang PR #847](https://github.com/vercel-labs/zerolang/pull/847).**
The [source build](PAIRWISE.md) handles all 16 pairwise instructions.
The separate-layout check now reaches `SSHLL` at word 4,573. The remaining
sections below document the **0.17.0 baseline** for comparison. See the
[verification roadmap](../../PLAN.md#whole-reader-verification-roadmap).

A whole-reader proof would relate every supported SQL statement and
well-formed input within documented bounds to the returned rows, including
NULL handling, arithmetic, ordering and errors. It would have to establish
the parser and planner invariants, handle each Parquet encoding, connect
worker results across synchronization points, and cover the transitions
through Linux. Robust rejection of malformed files would require its own
input and error contract. Running the 18 examples end to end checks useful
instances of this larger claim.

**ELF** is the Executable and Linkable Format that Linux loads. The
standalone verifier checks things such as mapped code and data, stack
permissions, declared instruction ranges and permitted control transfers.
A valid executable can fail the verifier's narrower rules. A passing
ELF check alone says nothing about the expected SQL answer.

## Two small programs isolate the failure

[exit.hex](exit.hex) and [pair.hex](pair.hex) are complete six-instruction
Linux ARM64 programs. They differ at just one word. They start with the
eight bytes `[1,0,0,0,0,0,0,0]`, reduce them and issue the Linux exit call.
[Both returned 1](../../benchmarks/results/verification/aggregate/visits.log)
on the benchmark guest. Their only syscall is declared for the ELF check.

| Test | Widen and sum all eight bytes, `UADDLV` | Widen adjacent pairs, `UADDLP` |
|---|---|---|
| `zero verify-elf` with the NEON profile | Accepted | `elf-inline-data` at file byte 4,104 |
| `zero prove --smt-only` up to the syscall | Proved `x0 = 1` and `x8 = 93` | Decode error at code byte 8 |
| Extend the accepted prefix through `svc #0` | Refused at code byte 20 | Already blocked at byte 8 |

The [instruction definition](https://www.scs.stanford.edu/~zyedidia/arm64/uaddlp_advsimd.html)
and the native test agree that `85 28 20 2e` is a valid instruction.
The [0.17 decoder](https://github.com/vercel-labs/zerolang/blob/835078a1acce3345f7a3c68610b216d37d1b4c71/src/verify/decode-arm64.ts#L2289-L2378)
has no case for this operation. Its [ELF caller](https://github.com/vercel-labs/zerolang/blob/835078a1acce3345f7a3c68610b216d37d1b4c71/src/verify/elf.ts#L2321-L2341)
uses the same error label for undecodable words and apparent inline data.
This refusal happens before either solver sees a formula. Adding decoder
support alone would also leave the operation in need of a mathematical
model. The implementation gives no reason for the omission.

The syscall refusal is a separate, documented [restriction of the
experimental proof mode](https://zerolang.ai/docs/prove). An accepted
syscall in the ELF policy does not supply the prover with Linux semantics.

## From the release to the next blocker

1. The original file has a read/execute load segment and an explicit
   writable, non-executable stack. The standalone scan stops at file
   byte **976**, a literal at reader word 200.
2. The [separate-layout trial](../../experiments/sql-separated.hex) moves
   all **19 literal regions** (1,660 bytes) into a read-only mapping.
   In the executable mapping their old positions contain `brk #0` traps.
   [The audit](layout.py) compares all 13,793 instruction positions,
   checks the destinations of 30 adjusted references and validates
   4,382 direct edges including 430 calls. The 68 returns are counted,
   with no claim about dynamic targets. All 18 SQL answers matched
   [DuckDB](../../benchmarks/results/verification/aggregate/separated.log).
3. The complete syscall list fails project validation because the
   verifier does not accept `fadvise64`. The reader has two apparent
   occurrences of Linux ARM64 call 223. The [emulator](https://github.com/vercel-labs/zerolang/blob/835078a1acce3345f7a3c68610b216d37d1b4c71/src/arm64/emu/syscall.ts#L132)
   knows its name. There are 60 static `svc` words, one of them behind
   an unconditional branch with no known incoming edge. This inventory
   uses nearby register assignments and cannot certify runtime values.
4. A second diagnostic forbids **all** authored syscalls to isolate
   decoding. The 224 declared code ranges cover every instruction.
   The verifier stops at file byte **83,640**, reader word 4,526,
   `uaddlp v2.4h, v1.8b`. That error really is code.
5. At the actual SQL entry the proof policy rejects the address calculation
   `adr` at byte 16. Probing the entry's `bl` instruction separately
   yields [an unmodeled call](https://github.com/vercel-labs/zerolang/blob/835078a1acce3345f7a3c68610b216d37d1b4c71/src/experimental/prove/smt-arm64.ts#L983).
   Probing its `svc` separately reproduces the syscall refusal.

### Instruction inventory

[frontier.py](frontier.py) submits unmodified contiguous spans to
`zero prove --smt-only --solver none`. It splits at refusals, resubmitting
prefixes when the decoder can preempt an earlier policy error. The 290
range probes account for all 13,793 instruction positions. This is a
static inventory. It includes code that may never run. Reaching a later
verification stage does not imply a proof or even a complete SMT model.

| Stage | Static positions | Breakdown |
|---|---:|---|
| Decoder | 37 | 5 UADDLP, 7 UADALP, 4 SADALP, 6 SSHLL, 4 SSHLL2, 2 USHL, 2 USHLL, 5 PRFM, 1 CRC32B, 1 CRC32X |
| [Proof policy](https://github.com/vercel-labs/zerolang/blob/835078a1acce3345f7a3c68610b216d37d1b4c71/src/experimental/prove/cli.ts#L2212-L2286) | 210 | 83 atomic or ordered memory operations, 60 SVC, 33 uses of X18, 28 ADR, 6 returns via registers other than X30 |
| Call semantics | Separate probe | The first direct call in the SQL entry is unmodeled |

The production reader has other obligations beyond these gates. Even a
decoder with every mnemonic would still need interprocedural contracts,
loop invariants, memory ownership and a concurrency model. None of these
experiments relaxes the tool's policy or marks reader code as trusted.

## Does the count need UADDLP?

The vector path processes eight selection bytes at a time. For example,
`[1,1,0,1,0,0,1,0]` becomes `[2,1,0,1]` in four 16-bit lanes. The next
instruction `UADALP` adds `[3,1]` into the two running 32-bit lanes.
A final horizontal addition gives four selected values. Mask construction,
value loads, SUM, MIN and MAX are separate work.

The [alternative](../../experiments/sql-counts.hex) uses `UADDLV` to put
four into one widened lane, then ordinary vector `ADD` to update only the
low counter. It occupies the same space. It changes the individual lane
values. The property that matters is their sum modulo 2³².

For prior unsigned lanes `L,H`, eight bytes `b0…b7` and `M = 2³²`, the
original mathematical result is

```text
((L + b0 + b1 + b2 + b3) mod M + (H + b4 + b5 + b6 + b7) mod M) mod M
```

The alternate state is `((L + sum(b)) mod M, H)`. Its final sum is
`(L + H + sum(b)) mod M`. A widened sum of any eight bytes is at most
2,040, so the first reduction is exact. With a total below M, the final
count is also exact. A surrounding loop must establish that bound before
claiming an unbounded mathematical count.

[The five witnesses](reductions.hex) set the vector inputs, use the exact
replacement and reduction words, and expose the intermediate state.
[The checker](reductions.py) binds those words to the trial image, verifies
only ten reader instructions changed, and checks the outputs against both
formulas. Z3 and Bitwuzla agreed on **15 conditions** across the five
witnesses, including satisfiability checks. This proves local arithmetic
against a specification of the original operation. The original instruction
itself is still refused. No whole-loop equivalence is claimed. The extra
positive and negative controls isolate the pair used at word 9,409.

A deliberately stronger claim asks for the full integer when the low
lane starts at 4,294,967,295 and a single byte contributes one. Both
solvers refuted it. The result is zero instead of 4,294,967,296. The
emulator reproduced the wrap in the count harness. This check
demonstrates why the bound matters. It does not show that a real page
can reach that many entries.

Unicorn ran 288 examples per count witness and per pair control, including
all 256 selection masks, arbitrary bytes and carry cases. It also ran the
actual aggregate loop on 288 inputs per image with short tails, nullable
fallbacks and signed extremes. Including the five-instruction exit prefix,
that is **2,593 bounded executions**. See the [timings and reachability
traces](../../benchmarks/results/verification/aggregate/README.md) for why
the release keeps the original vector loop.

## Reproduce

After the [tool setup](../README.md#run-from-the-project-root), run from
the repository root. The [driver](../whole.py) rebuilds the SQL release,
checks its digest, saves individual projects, solver inputs and receipts
under a new `.build/proof-reader-*` directory and checks the exact
expected refusals. It does not modify the ZeroLang toolchain.

```sh
.venv/bin/python verification/whole.py --with-emulation --out .build/reader.json \
  --receipts .build/reader-receipts.jsonl
.venv/bin/python tests/sql/check_reader.py
.venv/bin/python benchmarks/sql/check_counts.py
```

The first command returns zero when the **diagnostics** reproduce.
Add `--require-whole` to return status **2** while the whole proof is
blocked. Any unexpected failure or a changed verifier response requires
review. Omitting `--with-emulation` skips Unicorn. The last two commands
check [archived receipts](../../benchmarks/results/verification/reader-receipts.jsonl),
timing and path evidence offline. [The seven local SQL
proofs](../README.md#sql-frontend-and-workers) are a separate release check.
