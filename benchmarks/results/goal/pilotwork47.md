# Complete list per engine · v47 · 2 queries

Each engine visits every query once before switching. 4 measured rounds per query, plus one warmup list per engine in each direction. The first engine alternates by round. The second campaign reverses query order. One DuckDB 2.0.1 process stays open per direction, with eight threads. Each ZeroLang call starts a new process with the same CPU budget. Times include output. Query setup and validation are outside the timer. Every result matches the original 18-query run. The guest keeps its page cache between queries and sweeps. Disk reads are allowed. This test is separate from the published back-to-back comparisons.

Each summed speedup uses a sum of per-query medians. The sweep column instead gives the median of the complete time ratios for corresponding passes. A positive gap is the time ZeroLang must save to take half of DuckDB’s summed time. The 14 and four are subsets of the same passes.

| Direction | Queries | Geometric | ZeroLang ms | DuckDB ms | Summed | Gap ms | Sweep | Sweeps ≥ 2× |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Forward | All | 4.33× | 270.32 | 485.03 | 1.79× | +27.81 | 1.91× | 1/2 |
| Reverse | All | 3.31× | 287.34 | 414.05 | 1.44× | +80.32 | 1.46× | 0/2 |
| Both | All | 3.31× | 273.91 | 427.07 | 1.56× | +60.38 | 1.46× | 1/4 |

## Paired queries

Engine medians in milliseconds. Speedups are medians of per-round DuckDB / ZeroLang times. The remaining columns give median whole-guest CPU time in milliseconds and the number of calls reporting block reads, ZeroLang first. Guest reads can hit the host cache.

| Query | ZeroLang | DuckDB | Forward | Reverse | All | CPU | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q8 grouped count | 3.55 | 33.48 | 10.45× | 8.05× | 8.05× | 24.5 / 195.1 | 0 / 0 |
| Q6 distinct phrases | 270.36 | 393.59 | 1.79× | 1.36× | 1.36× | 1999.0 / 3031.1 | 0 / 0 |

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [pilotwork47-a-load](pilotwork47-a-load.csv) | 0 | 0 | 248 | 0 | 1,467 | 3,674 | [Before](pilotwork47-a-load-start.txt) · [After](pilotwork47-a-load-end.txt) |
| [pilotwork47-b-load](pilotwork47-b-load.csv) | 0 | 0 | 8 | 2 | 1,004 | 1,308 | [Before](pilotwork47-b-load-start.txt) · [After](pilotwork47-b-load-end.txt) |

[pilotwork47-a](pilotwork47-a.csv) · [pilotwork47-b](pilotwork47-b.csv)
## Fixed work around each call

This diagnostic launches eight independent copies of a verified loop before and after each query, outside the timer and outside the resource snapshots. Each program adds the integers 1 through 4,194,304, verifies timing calls and writes a fixed-size record. The harness checks every sum and interval. The probes change pacing and CPU demand. These results stay separate from the two release panels. No query time is adjusted or removed.

Times in ms. For a call, the fixed-work result is the median of 16 readings. The two probe columns compare the fastest and slowest call on this query. Thread time is guest CPU charged to the probe. Wall time includes waits. Rank correlations compare probe thread time to query wall time and to all guest user CPU during the query. They describe association only. A brief measurement before or after a query can miss a stall inside it.

| Query | Engine | Fast → slow | Query wall | Probe thread | Probe wall | ρ wall | ρ user |
|---|---|---|---:|---:|---:|---:|---:|
| Q8 grouped count | ZeroLang | A2 → B2 | 3.08 / 4.82 | 1.40 / 1.76 | 1.40 / 1.76 | +0.40 | +1.00 |
| Q8 grouped count | DuckDB | B1 → A2 | 27.89 / 40.46 | 1.38 / 1.41 | 1.38 / 1.41 | +0.80 | +0.80 |
| Q6 distinct phrases | ZeroLang | A2 → B2 | 222.80 / 336.79 | 1.40 / 1.43 | 1.40 / 1.44 | +0.40 | +0.40 |
| Q6 distinct phrases | DuckDB | B1 → A2 | 332.59 / 543.06 | 1.40 / 1.41 | 1.40 / 1.41 | +0.40 | +0.40 |

## Before and after

Rank correlations between each probe wave and the measured query time. The final column compares the two waves. Low agreement limits how much the short probes can explain about an individual call.

| Query | Engine | Before | After | Before vs after |
|---|---|---:|---:|---:|
| Q8 grouped count | ZeroLang | +0.40 | +0.80 | +0.80 |
| Q8 grouped count | DuckDB | +0.40 | +0.80 | +0.80 |
| Q6 distinct phrases | ZeroLang | -0.80 | +0.80 | -1.00 |
| Q6 distinct phrases | DuckDB | +0.80 | +0.40 | +0.80 |

[Paired measurements](pilotwork47-paired.csv) · [First order](pilotwork47-a-fixed.csv) · [Second order](pilotwork47-b-fixed.csv)
