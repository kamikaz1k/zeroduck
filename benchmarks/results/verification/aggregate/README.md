# Does the reader need this ARM64 instruction?

**Keep the vector loop. The particular pair of instructions looks
replaceable.** On the six queries that reached a changed site, the
five-site substitute won 285 of 576 paired timings. Its median paired
time was 0.14% higher. The sum of query medians was 0.19% lower. Neither
measurement justifies a speed claim. The [release SQL benchmark](../../sql/README.md)
stays at **2.063× DuckDB** over the original 18, with its original binary.

The [verification report](../../../../verification/reader/README.md)
explains why we tried this. ZeroLang's verifier cannot decode `UADDLP`.
We substituted `UADDLV` plus `ADD` for `UADDLP` plus `UADALP`.
This keeps the selection count in the same number of bytes. It does
not give us a whole-reader proof. All timed ZeroDuck variants below
are 57,008 bytes. The [much larger layout experiment](../../sizes/README.md)
was used only for answer checking.

## Which instructions run?

The five sites are at reader words **A** 4,526, **B** 4,568, **C** 9,328,
**D** 9,380 and **E** 9,409. Word zero starts at file byte 176.
An [untimed trace](visits.csv) records each site reached by a statement.
We ran each statement twice, checked every answer against its published
digest and required both observations to agree. Only six queries reached
a changed site. **B had no runtime coverage here.** Its local proof does
not test the surrounding path.

| Query | Sites | Visits to E | Release ms | Five-site trial ms | DuckDB ms | Trial wins / 96 |
|---|---|---:|---:|---:|---:|---:|
| Taxi | C, E | 3,777,275 | 11.874 | 11.801 | 32.250 | 48 |
| Region widths | A, C, E | 646,557 | 4.548 | 4.556 | 9.445 | 49 |
| Lineitem | C, E | 7,458,190 | 47.421 | 47.484 | 128.329 | 52 |
| Advertising count | C | 0 | 4.234 | 4.228 | 30.580 | 51 |
| Q37 | C, D | 0 | 30.075 | 29.679 | 59.511 | 39 |
| Q38 | C, D | 0 | 14.189 | 14.382 | 37.322 | 46 |
| **Sum of unrounded medians** | | | **112.339** | **112.128** | **297.435** | **285 / 576** |

This repeat used all six engine orders in 48 rounds per query per
direction, with the proof processes finished. The release and trial each
measured about **2.65×** DuckDB on these six alone. Forward and reverse
paired median trial/release ratios were **0.998** and **1.009**.
A ratio below one here means the trial used less time.
See [forward](reached-forward.csv), [reverse](reached-reverse.csv)
and [the validated summary](summary.json).

The [presence build](../../../../experiments/sql-visits.hex) executes each
displaced original instruction and writes markers to standard error.
It suppresses duplicates with bits in the unused upper half of V31.
Only presence matters. A separate [untimed counter](../../../../experiments/sql-visit.hex)
adds one to the 128-bit SUM per visit to E. We subtract the release SUM
and check the other fields, including the repeated value in the fraction.
The three exact counts are for the measured files. Zeroes elsewhere
mean the presence trace never observed E. Neither instrumented program
is used for timing.

## How much of the speed is from vectorization?

A second experiment changes only E. The [two-word trial](../../../../experiments/sql-across.hex)
keeps the full vector loop. The [scalar control](../../../../experiments/sql-scalar.hex)
changes one branch to use the existing fallback for every span at word
9,394. That also removes vector loads, SUM, MIN and MAX work in that loop.
It cannot isolate the cost of one instruction.

| Query | Paired median trial / release | Paired median scalar / release | Scalar losses / 48 |
|---|---:|---:|---:|
| Taxi | 0.979 | 1.743 | 48 |
| Region widths | 1.024 | 1.210 | 39 |
| Lineitem | 0.994 | 1.647 | 47 |

This [forward](carry-forward.csv) and [reverse](carry-reverse.csv)
crossover balances both position and preceding engine, including transitions
between rounds. We repeated a 12-order schedule twice per direction.
The [initial](forward.csv) [comparison](reverse.csv) instead used every
permutation of four engines once per direction. It balanced preceding
engines inside rounds only. There the three scalar ratios were 1.772,
1.248 and 1.641. Both designs show a substantial cost from removing the
loop, with much smaller fluctuations from changing how it counts.

## Why the 18-query result was misleading

In the [first full](all-forward.csv) [comparison](all-reverse.csv) the
release took 2,694.814 ms, the [five-site trial](../../../../experiments/sql-counts.hex)
2,546.534 ms and DuckDB 5,638.340 ms, summed across query medians. That
suggested a jump from 2.09× to 2.21×. The trial won just 205 of 432 pairs.

**Q14 and Q15 accounted for 85% of the apparent 148.28 ms saving. Neither
executed a changed instruction in the traces.** The six that did took
115.06 ms on the release and 119.30 ms on the trial in that run.
Host work overlapped parts of the diagnostic campaign. Median one-minute
load reached 24.38 on a 10-CPU host during the reverse pass. This is why
we separately retested all six, including Q37 and Q38. The repeat showed
no reliable advantage. See [host measurements](summary.json) for the
load and swap deltas. We discarded no measured rounds.

## Method and reproduction

The same [original SQL text](../../sql/archive.tsv) was sent on every
call, including parsing, planning and output. The persistent Apple Linux
VM had eight vCPUs and 5 GiB. The timer used the monotonic clock. ZeroDuck
started a process per call, while DuckDB 2.0.1 stayed open per query.
Round zero warmed all engines and is excluded. We checked results outside
timing against [published answers](../../../sql/cases.tsv), then compared
each later output byte for byte after the established rank normalization.
The [separate-layout check](separated.log) matched all 18 and contributes
no timing. Both [six-instruction ELF controls](visits.log) exited with 1.

The [audit](../../../sql/check_counts.py) checks exact image digests,
the changed instruction positions, text and result hashes, schedules,
timers, host traces, counter deltas and the [summary](summary.json).
The timing summary has one entry per query. `trial_wins` is always
relative to the release. Both speedups use DuckDB time divided by
the corresponding ZeroDuck time. Use Python with assertions enabled.

```sh
# From the repository root. Offline, with no VM or datasets required.
.venv/bin/python benchmarks/sql/check_counts.py

# Optional. Use the original staged Apple guest and run one campaign at a time.
run=$(mktemp -d .build/aggregate.XXXXXXXX)
benchmarks/vm/guests.sh apple bash /scripts/sql/check_inputs.sh > "$run/inputs.log"
cmp "$run/inputs.log" benchmarks/results/sql/inputs.log
bash benchmarks/sql/counts.sh all "$run"
.venv/bin/python benchmarks/sql/check_counts.py --run "$run" --write
```

See the [guest setup](../../../sql/README.md#repeat-the-timed-workload).
`pack` only rebuilds the diagnostic images. `first` and `repeat` allow
the two measurement stages to be run separately in the same new directory.
