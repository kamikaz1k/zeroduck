# Checking the Parquet readers with ZeroLang

**The proofs cover selected instructions. Whole-reader verification is still blocked.**
The [recorded run](../benchmarks/results/verification/results.json) used the
[0.17.0 release](https://github.com/vercel-labs/zerolang/releases/tag/v0.17.0)
and its [experimental prover](https://zerolang.ai/docs/prove). It targets Linux
AArch64, with Z3 5.1.0 and Bitwuzla 0.11.1 running on an Apple Silicon Mac.

The three repacked files matched the [CLI](../benchmarks/results/goal/sample48-selection.json)
and [session](../benchmarks/results/goal/sample48-open-selection.json) benchmark
digests. The default command, the 0.14.1 packer and all reader bytes are unchanged.
The Python files here describe tests, reference results and proof obligations.
The readers execute the original hand-authored instructions.

## What passed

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

**The ELF check refused all three images.** Each ELF has one read/execute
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
```

The default command always runs the layout checks and reports the
known ELF refusal separately. It requires fresh proofs, checks the
receipt and solver input digests, tests all known answers and runs the
negative controls. A timeout, unknown result, missing solver or emitted
query without a proof fails the run. Each run prints a fresh directory
under `.build/proofs/` with the input specifications, hints, cases,
formatted text, SMT-LIB files, JSON receipts and diagnostics.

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
