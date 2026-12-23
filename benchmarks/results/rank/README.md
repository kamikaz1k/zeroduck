# What limits string grouping on v32?

**Keep v32 in the persistent Apple guest.** A smaller initial hash table helped
both original ClickBench reports. It slowed exact distinct at full scale and
lost most sparse 1,024-key comparisons. None of the experiments reached the
2× target on the original reports. All candidate images remain experimental.

[Measured tables](tables.md) · [Repeat run](recheck.csv) · [Row-group bounds](pruning.csv) · [All output groups](local-groups.csv) · [Packed checks](layout.log)

## Decision on the original data

The repeat used the same 99,997,497-row input for each engine, eight guest
CPUs, Linux-local ext4, one warmup and ten rotating rounds. Values are
median wall milliseconds. Speedup is the median of the paired v32 / trial
ratios. Each ZeroLang invocation starts fresh. DuckDB 2.0.1 uses a resident
CLI. Both write CSV before the timer stops. The harness compares bytes
after timing. These local results include host scheduling noise.

| Query or control | v32 | 16 MiB, 16 probes and final mix | DuckDB | Paired speedup | Trial wins vs v32 |
|---|---:|---:|---:|---:|---:|
| Q37, URL top ten | 97.50 | 90.36 | 58.70 | 1.11× | 9/10 |
| Q38, Title top ten | 51.41 | 44.57 | 36.42 | 1.17× | 10/10 |
| Q6, exact distinct phrases | 611.20 | 718.63 | 459.77 | 0.83× | 2/10 |
| Dense Snappy URL groups | 160.83 | 164.94 | 90.59 | 1.00× | 5/10 |
| Dense synthetic, 500,000 possible keys | 119.41 | 92.54 | 50.95 | 1.34× | 7/10 |
| Sparse synthetic, 1,024 possible keys | 9.40 | 11.35 | 16.32 | 0.84× | 2/10 |

The [first phrase run](phrases.csv) was noisy. Q6 medians were 755, 1,282
and 882 ms in the same column order. The v32 versus DuckDB ordering flipped
on repeat. The trial lost to v32 in 14 of 16 pairs across both runs.
On eight files the trial beat v32 in five of six distinct comparisons and
all six top-ten phrase comparisons. The eight-file model query was close
to unchanged. Keeping the smaller data alone would have hidden the problem.

## Where the time goes

* **The busiest worker determines most of the original reports' latency.**
  Of 325 row groups, only four in three files could contain CounterID 62.
  Five workers issued zero key lookups. The busiest performed 59.1% on Q37
  and 92.7% on Q38. The median worker finished in about 2 ms while the
  longest took 83.82 and 46.30 ms. Parent ranking took 3.06 and 0.52 ms.
  [Row-group scheduling](schedules.csv) lost all 12 pairs on each original
  query. A queue of whole row groups still has only four eligible tasks.
  Dense URL grouping is different. Its parent walk took 22.73 ms.
* **Page faults matter even with warm data.** The [compact trial](../../../experiments/mix-local.hex)
  reduced minor faults summed across workers from 53,789 to 35,604 on Q37
  and from 37,694 to 23,665 on Q38. Worker system CPU fell from 45 to 20 ms
  and 35 to 18 ms. These include shared pages first touched by different
  processes. They cannot measure hardware cache misses or physical reads.
* **Key distribution changes the outcome.** v32 had 0.797 extra probes per
  lookup on the dense synthetic identifiers. A small fingerprint reduced
  full byte comparisons from 1.658 to 1.132 while leaving probes unchanged.
  Mixing the final bytes with the existing multiplier and folding the high
  half, plus 16 nearby probes in a 16 MiB bank, brought extra probes to
  0.142. With eight MiB and the old mix they rose to 4.046. The four-byte
  suffix experiment helped the dense case but lost the sparse comparison.
* **Overflow explains the risk at scale.** The [v32](distinct-v32.csv) and
  [compact](distinct-local.csv) workers each issued 34,091,035 lookups for
  Q6. Extra probes per lookup rose from 0.467 to 3.015. Worker user CPU
  rose from 3.21 to 4.82 seconds in aggregate. The same trial on eight
  files had only 0.062 extra probes per lookup. With identical mixing and
  a 16 MiB first bank, shortening the initial search to four slots brought
  the full Q6 paired ratio back to 1.02× but lost every dense Snappy URL
  pair. The 32 MiB version still regressed on sparse synthetic data.

## Measurement and validation

[Diagnostic images](../../rank-v32.hex) add worker-local 32-bit counters,
ARM generic timer snapshots and Linux resource usage. Each profile checks
all eight PID pairs and the parent's ordered timestamps. Launch through
reaping includes process overhead. Worker CPU is summed by PID after
subtracting entry values. Scalar distinct skips ranking. A lookup means an
intern request. A dictionary entry may have no selected row, and reserving a
record can lose a publication race. Use the [uninstrumented runs](tables.md)
for comparisons. The [memory notes](../../../engine/MEMORY.md#v32-grouping-diagnostics-and-experimental-first-banks)
document the diagnostic stack and overflow arithmetic.

All 2,844 measured outputs and 330 warmups in the archived timing sets
matched. Four variants also matched all 298,787 Q37 and 42,155 Q38 groups
under both schedules. The [collision fixture](collisions.log) put 27
different keys on one probe path across eight PLAIN and dictionary files.
All twelve readers matched DuckDB in both modes. An early experimental
branch cleared the overflow marker on the first collision. Its timings
were discarded. The [static check](../../../tests/check_banks.py) now
checks the exact non-switch branch destination on every compact variant.

From the project root, run `bash tests/layout.sh` for the packed checks,
`.venv/bin/python benchmarks/vm/rank_report.py` for the saved tables or
`bash benchmarks/vm/rank.sh` for a fresh run with the [staged Apple VM](../../vm/README.md)
and original host shards. The replay uses the same workloads and rounds.
It groups diagnostic runs together and writes to a fresh build directory.

Next measure how much time the slowest worker spends decoding pages,
materializing dictionary entries and processing selected keys. Test page
splits only with a plan for dictionary ownership and mask alignment.
Keep Q6, dense URLs and sparse 1,024-key cases as separate acceptance tests.
