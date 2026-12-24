# The original count and sum instructions now have local proofs

[ZeroLang PR #847](https://github.com/vercel-labs/zerolang/pull/847) adds
`UADDLP`, `UADALP` and `SADALP`. We tested [commit c4c6503](https://github.com/vercel-labs/zerolang/commit/c4c6503c08b3b81d2f3b129434b17905773535e2)
against the [0.17.0 baseline](README.md). The tool changed. ZeroDuck still
uses the same 57,008-byte executable and vector loop as the [SQL benchmarks](../../benchmarks/results/sql/README.md).

**The whole reader remains unproved.** The [recorded run](../../benchmarks/results/verification/pairwise.json)
establishes the arithmetic of selected instructions with explicit register
inputs. The reader still has to supply those inputs correctly, bound its
loops and memory accesses, handle Linux errors and combine worker results.

| Check | ZeroLang 0.17.0 | PR build |
|---|---|---|
| [Tiny ELF](pair.hex), exit declared | Decoder stops at byte 4,104 | ELF accepted |
| Same ELF, five instructions before `svc` | Decode failure at code byte 8 | Proved status 1 and Linux exit number 93 |
| Include `svc` in the arithmetic proof | Stops at code byte 8 | Syscall refused at byte 20 |
| [Seven-instruction count](count-pair.hex) | Decode failure at byte 8 | Proved for all eight-byte inputs and both starting counters |
| Full eight-row aggregate, words 9,397 through 9,485 | `UADDLP` at 9,409 | `SSHLL` at 9,412 |
| Original reader ELF | Literal at byte 976 | Same literal |
| Separate constants, full Linux policy | `fadvise64` unsupported | Same policy refusal |
| Separate constants, diagnostic forbids syscalls | `UADDLP` at reader word 4,526 | `SSHLL` at word 4,573 |
| Decoder refusals in 13,793 instruction positions | 37 | 21 |
| Policy refusals | 210 | 210 |
| First direct SQL call, isolated | `BL` unmodeled | `BL` unmodeled |

## Why the state matters

Take eight selected-row flags `[1,1,0,1,0,0,1,0]`. The first instruction
widens and adds neighbors, producing `[2,1,0,1]`. The next instruction
adds three to the left counter and one to the right. A different reduction
could put four in the left lane and still return the same final total.

The original update now has a stronger check. For arbitrary unsigned bytes
`b0…b7` and initial 32-bit counters `L` and `H`, both solvers verified

```text
nextL = (L + b0 + b1 + b2 + b3) mod 2³²
nextH = (H + b4 + b5 + b6 + b7) mod 2³²
total = (nextL + nextH) mod 2³²
```

The count equals the mathematical sum when that sum fits in 32 bits.
A negative control starts at `L = 4,294,967,295`, `H = 0` and adds one.
Both solvers refute the unbounded claim. The emulator returns zero.
This establishes a bound a caller must meet. It supplies no evidence
that a valid page in the benchmark violates that bound.

For value sums, the proof checks two independent 64-bit accumulators.
Each receives two 32-bit values, sign-extended for `SADALP` or
zero-extended for `UADALP`. Each addition wraps at 64 bits.

## Evidence and limits

The [driver](../pairwise.py) binds the [handwritten witnesses](pairwise.hex)
to the measured reader by comparing the instruction bytes. The witnesses
load arbitrary input registers, execute the original arithmetic and expose
the outputs. They isolate the operation from its callers and surrounding
control flow. Two pairs of sites share identical instruction words.

| Local theorem | Distinct proofs | Reader positions covered | Emulator runs |
|---|---:|---:|---:|
| Both count lanes and the final total | 5 | 10 | 1,440 |
| Signed and unsigned wide sums | 4 | 6 | 1,152 |
| Minimal count control | 1 | Repeats a count above | 288 |
| Exit prefix control | 1 | Standalone fixture | 1 |
| **Total** | **11** | **16 distinct** | **2,881** |

Z3 and Bitwuzla agreed on **32 verification conditions**. In 11 checks
the input assumptions were satisfiable. In the remaining 21, no input
satisfying those assumptions could violate the stated property in the model.
The [receipts](../../benchmarks/results/verification/pairwise-receipts.jsonl)
also contain the separate overflow refutation. The driver disables caching,
checks the solver inputs against their digests and requires a second answer
on every condition. Both solvers share ZeroLang's model. The upstream
tests also compare the model with an emulator and a real ARM64 processor
for both vector widths and all three source sizes.

Separately, 500 diagnostic ranges cover the original program, isolating
each previous refusal. The 16 affected instructions now emit formulas.
Fourteen shifts, five prefetch hints and two CRC operations remain
undecodable. The [roadmap](../../PLAN.md#whole-reader-verification-roadmap)
tracks these and the larger obligations. Static instruction counts do
not measure the fraction of SQL behavior proved.

The next useful change is `SSHLL`. It blocks the isolated aggregate and
the separate-layout ELF. In the aggregate, `neg` first turns each selected
byte into `0xff`. Widening it as a signed value preserves the all-ones
mask for the wider data lanes. Zero extension would give `0x00ff` and
drop bits when selecting a value. The two aggregate probes check that
the positional and SQL binaries have identical bytes in this range.

## Upstream tests

The four affected upstream test files exercise decoding, verification,
the concrete CPU model and NEON proofs. These results use the same
Apple silicon machine throughout.

| Local environment | Passed | Skipped | Failed |
|---|---:|---:|---:|
| macOS ARM64, Node 24.24.0 | 44 | 0 | 0 |
| macOS ARM64, compiled `scriptc --strict` CLI | 44 | 0 | 0 |
| Linux ARM64, Node 24.24.0 in Apple Containers | 43 | 1 | 0 |
| Linux x86-64, Node 22.23.2 under Rosetta | 43 | 1 | 0 |

Both Linux containers lacked the optional Python Capstone comparison.
Live Z3 proofs and the Capstone comparison ran on macOS. The separate
parity tests compared 115 cases and 91 CLI cases without a mismatch.
The Linux x86-64 run exercises the tools under translation. It supplies
no independent physical CPU measurement.

The full upstream suites on macOS had failures outside these four files.
The 141 Node and 142 compiled failures outside the live solver reruns
also occurred on unmodified `7018bf6`. Examples include tests requiring
Linux kernel headers and tests for x86 CPU features. Of 16 failed live
solver tests across the two runtimes, 14 passed on targeted reruns.
Both remaining failures were the x86 `0grep-count_lf_sse2` negative
control. With Z3 5.1.0 both revisions returned `UNKNOWN` where the test
requires `REFUTED`. Review the [upstream checks](https://github.com/vercel-labs/zerolang/pull/847/checks)
separately.

## Reproduce

Use the [existing tool setup](../README.md#run-from-the-project-root),
including Z3, Bitwuzla, Capstone and Unicorn. Build the PR in a separate
checkout with Node 24 and pnpm 11.29.0. From the ZeroDuck repository root
on an ARM64 Mac, run the following commands. The first command expects
a new sibling directory. The proof requires permission for Unicorn's
executable memory mapping.

```sh
git clone https://github.com/vercel-labs/zerolang.git ../zerolang-pairwise
git -C ../zerolang-pairwise fetch origin refs/pull/847/head
git -C ../zerolang-pairwise checkout --detach c4c6503c08b3b81d2f3b129434b17905773535e2
(
  cd ../zerolang-pairwise
  pnpm install --frozen-lockfile
  node scripts/fix-scriptc-modes.mjs
  pnpm run build
)
.venv/bin/python verification/pairwise.py --zerolang ../zerolang-pairwise \
  --out .build/pairwise.json --receipts .build/pairwise-receipts.jsonl
```

For offline review, the following commands check the archived baseline
and patch results against the reader, witnesses, specifications, hints
and query records without downloading or running a toolchain.

```sh
.venv/bin/python tests/sql/check_reader.py
.venv/bin/python tests/sql/check_pairwise.py
```

Use [the original whole-reader command](README.md#reproduce) with
`--require-whole` for the explicit failing gate. The patch command above
succeeds only when the expected local proofs and the remaining refusals
all reproduce.
