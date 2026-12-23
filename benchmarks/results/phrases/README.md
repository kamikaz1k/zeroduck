# ClickBench Q13 on eight million rows

The reader matched DuckDB 2.0.1 on [all 725,147 groups](capacity.log)
and on every timed top ten. Q13 counts nonempty SearchPhrase values
and returns the ten most frequent. These runs use original shards 0–7,
not the full 100-shard dataset. The model case counts occurrences as
a low-cardinality control. Q11 needs distinct users.

## Final timings

Warm medians in milliseconds. The right column takes the median of
paired ratios, so it can differ from dividing the two medians. Above
1 means ZeroLang was faster. The paired model result is close and noisy.

[Raw columnsPhrases trials](final-columnsPhrases.csv)

| Workload-workers | ZeroLang ms | DuckDB ms | Median DuckDB / ZeroLang |
|---|---:|---:|---:|
| model-8m | 11.04 | 11.32 | 0.93× |
| phrase-1m-1 | 15.95 | 13.10 | 0.83× |
| phrase-1m-8 | 15.73 | 13.87 | 0.82× |
| phrase-8m-8 | 147.89 | 82.23 | 0.54× |
| phrase-8m-rg | 95.25 | 83.31 | 0.85× |
| phrase-8m-1 | 281.18 | 343.81 | 1.23× |

[Raw columnsClick8 trials](final-columnsClick8.csv)

| Workload-workers | ZeroLang ms | DuckDB ms | Median DuckDB / ZeroLang |
|---|---:|---:|---:|
| Q2 | 5.24 | 9.14 | 1.78× |
| Q8 | 5.64 | 8.90 | 1.60× |
| Q21 | 125.21 | 211.16 | 1.68× |

[Raw columnsGroup trials](final-columnsGroup.csv)

| Workload-workers | ZeroLang ms | DuckDB ms | Median DuckDB / ZeroLang |
|---|---:|---:|---:|
| prefix-8 | 140.59 | 296.62 | 1.81× |
| model-8 | 19.38 | 26.34 | 1.36× |
| width-8 | 27.41 | 39.19 | 1.39× |
| prefix-1 | 477.47 | 970.98 | 2.03× |
| model-1 | 79.32 | 102.29 | 1.21× |
| width-1 | 112.50 | 159.13 | 1.41× |

The 8m-8 case assigns files to eight workers. The 8m-rg case shares row
groups across eight workers. DuckDB uses eight threads for both. A single
file provides little file-level parallelism. The [previous reader](../click-reads/README.md)
took 23.85 ms serially on the first shard and rejected eight shards.

## What changed

Sequential experiments with the same eight files and whole-file scheduling.
These are separate runs, so small differences are inconclusive.

| Checkpoint | ZeroLang serial ms | ZeroLang eight workers ms | DuckDB eight threads ms |
|---|---:|---:|---:|
| [Single decode, shared counts, radix ranking](radix.csv) | 508.29 | 519.83 | 88.52 |
| [Keep only the best ten while ranking](top.csv) | 389.75 | 358.59 | 83.39 |
| [Reserve 64 KiB extra per allocation refill](block.csv) | 399.50 | 186.81 | 83.30 |
| [Word-sized hash, copy and equality loops](words.csv) | 275.44 | 144.68 | 84.94 |

Allocation batching helped parallel execution far more than serial.
This suggests contention on the shared cursor. Work distribution mattered
too. Uncompressed phrase chunks vary from roughly 1.5 MB on shard 0 to
25.7 MB on shard 2. [Repeating the test](repeat.csv) gave 142.38 ms by
file and 101.10 ms by row group. Even with better balance, DuckDB still
wins on eight threads. Test uniform and hot keys at fixed byte volume
before introducing a second counting strategy.

## Memory and bounds

Sampled peak proportional set size in KiB, summed across the process tree.
[ZeroLang](memory.csv) and [DuckDB](duck-memory.csv) ran separately with
fresh processes. Sampling can miss peaks, especially with only five
samples in the row-group run. Treat these as observations, not limits.

| Eight million rows | ZeroLang total | ZeroLang anonymous | DuckDB total |
|---|---:|---:|---:|
| Serial | 166988 | 12300 | 220136 |
| Files | 162784 | 45080 | 435606 |
| Row groups | 152555 | 65600 | 413628 |

The [shared mapping](../../../engine/MEMORY.md#shared-byte-grouping)
reserves 256 MiB of virtual space, including 200 MiB for records.
One million distinct synthetic short keys succeeded. At 1.65 million
the reader returned status 2 with empty stdout. Capacity varies with
key lengths and concurrent reservations. No spill is implemented.

## Reproduction

Run `bash benchmarks/clickbench.sh` from the project with shards 0–7
available. The optional full mode extends the filtered counts only.
The [trial driver](../../join_trials.sh) uses Linux ARM64 Docker with
3 GiB memory, alternating order, one warmup and seven measured pairs.
The CSV label `join` denotes the table reader, launched per trial.
DuckDB uses a resident CLI. Both write complete results to tmpfs.
[Timed SQL](../../phrases.sh) reads strings and hex-encodes returned
keys for CSV. Ties have no defined secondary ordering. The separate
[full check](../../click_limit.sh) groups raw bytes without LIMIT and
sorts both CSV streams outside timing to compare hashes regardless of
tie order. [Validation](validation.log) includes static checks, 1,685
table cases, 168 reader checks, nine SQL checks and 612 damage probes.
