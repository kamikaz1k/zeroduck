# Compact dimensions and private worker hashes

[Measurements](tables.md) · [Checks](checks.log) · [Memory layout](../../../engine/MEMORY.md) · [SQL and binary hashes](reduce-repeat.log)

Across two runs of 4,194,304 fact rows, the eight-worker global aggregate
on 131,072 random keys took 35.09 ms against 56.61 ms for the previous
worker-local reader and 41.50 ms for DuckDB 2.0.1. Grouping by the 98
dimension attributes took 35.08 ms against 53.57 and 54 ms. Both joins
beat their predecessor in all 14 paired rounds on those inputs. The
paired DuckDB speedups were 1.14× and 1.54×. The twofold target remains
workload dependent. Smaller builds and duplicated dimensions reached it.

## Build

The dimension now stores just an integer key and multiplicity. This cuts
the bucket array from 16 to 4 MiB, with the same 262,144 slots, wrapped
linear probing and a separate NULL slot. The scalar reader skips redundant
measure arithmetic on the dimension. The grouped reader keeps the original
attribute records. Both use a scaled bucket offset to continue a lookup
at the first private hole instead of restarting the hash calculation.

[Build-only controls](build.csv) stop at instruction 4792, before setting
up fact scanning or forking. Their times include process startup, scan
and exit. With 131,072 keys, 12 measured alternating rounds after warmup
gave 9.06 → 3.49 ms scalar and 9.39 → 4.37 ms grouped. Small builds are
close to process startup time. These controls isolate ZeroLang phases.
DuckDB comparisons use complete queries.

## Worker profile

The [old](before.pc) and [new](after.pc) child samplers arm SIGPROF
independently after fork. Eight executions per workload are compared
byte for byte with the original result. The [parent](parent.pc) is
sampled separately. On the large random case, the old first multiplicity
store at instruction 4821 accounted for 605 of 2,191 worker samples.
The new run had zero of 1,215 there and 13 around the page preparation
request. The measure loop at 2061–2091 still took 448 samples. The parent
had only 23 samples, eight at build insertion. These are sampled program
counters subject to timer granularity and interrupt skid. They cannot
identify exact fault counts or hardware cache misses.

The reader asks Linux to prepare writable private hash pages before the
first probe when the build has at least 16,384 distinct keys. The threshold is a
heuristic and still needs a finer sweep. The [compact-only](compact.csv)
trial helped build time. [Early preparation](prefault.csv) helped further.
[Waiting for 512 distinct matches](demand.csv) lost most of the gain on
random keys. The [direct probe](direct.csv) removed redundant hashing.
These exploratory runs used dense INT32 dimensions. Their intermediate
scalar readers had a plain INT64 cursor bug and are excluded from the
final comparisons. The final reader advances the physical cursor by
eight bytes per defined value while advancing logical rows independently.
Both [sparse runs](sparse-repeat.csv) match after that fix.

## Cost and counterexamples

- Eight workers can commit 128 MiB of private hashes even when only ten
  keys qualify. Sampled total PSS on the selective grouped case went from
  95.5 MiB [previously](old-memory.csv) to 198.0 MiB [now](memory.csv).
  Sampling saw nine and eight processes respectively. Short-lived workers
  make these snapshots lower bounds.
- The [forced-failure comparison](hint-repeat.csv) substitutes a negative
  return for the page request. All [396 checks](nohint-checks.log) still
  pass. Preparing pages helped full-hit workloads but hurt both selective
  cases relative to that control. One global round was noisy. Consider a
  pre-probe estimate of qualifying keys before extending this heuristic.
- Unique-attribute output took 140.09 ms versus 157.85 previously. Shared
  row-group scheduling still trailed DuckDB on the global dynamic control.
- The small generated dimensions on taxi, ClickBench and SF10 do not
  trigger page preparation. Taxi and SF10 were essentially flat by paired
  ratio. ClickBench lost 11 of 14 paired rounds against the previous
  reader. All three beat DuckDB at the median, with visible run-to-run noise.

## Reproduce

Run `benchmarks/join.sh probe` from the project root with the existing
Linux ARM64 DuckDB CLI. This produces one pass. Run twice for the paired
tables. After preparing the [public facts](../join/README.md), use
`bash /scripts/probe_compare.sh time public` inside the same benchmark
container for the additional controls. The [static audit](../../../tests/check_probe.py)
compares timed and sampled images with their corresponding readers.

The isolated Linux ARM64 container has 3 GiB RAM. See [dense inputs](files.txt),
[extra dimensions](extra.txt) and [sparse inputs](sparse.txt). The sparse
test maps the dense IDs bijectively into signed 64-bit keys. Timing uses
the [previous protocol](../reduce/README.md), rotating three arms, dropping
one warmup and retaining seven rounds per run. Every output is compared.
Tables show medians of milliseconds and median within-round speed ratios.
The original arm here is the previous worker-local implementation. The
hint table changes only the page request. No timings mix sampled and
unsampled executions.
