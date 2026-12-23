# Complete list per engine · v47 · 4 queries

Each engine visits every query once before switching. 4 measured rounds per query, plus one warmup list per engine in each direction. The first engine alternates by round. The second campaign reverses query order. One DuckDB 2.0.1 process stays open per direction, with eight threads. Each ZeroLang call starts a new process with the same CPU budget. Times include output. Query setup and validation are outside the timer. Every result matches the original 18-query run. The guest keeps its page cache between queries and sweeps. Disk reads are allowed. This test is separate from the published back-to-back comparisons.

Each summed speedup uses a sum of per-query medians. The sweep column instead gives the median of the complete time ratios for corresponding passes. A positive gap is the time ZeroLang must save to take half of DuckDB’s summed time. The 14 and four are subsets of the same passes.

| Direction | Queries | Geometric | ZeroLang ms | DuckDB ms | Summed | Gap ms | Sweep | Sweeps ≥ 2× |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Forward | All | 3.57× | 83.48 | 254.74 | 3.05× | -43.89 | 3.13× | 2/2 |
| Reverse | All | 3.80× | 88.77 | 247.15 | 2.78× | -34.80 | 2.80× | 2/2 |
| Both | All | 3.72× | 85.47 | 252.88 | 2.96× | -40.97 | 2.92× | 4/4 |

## Paired queries

Engine medians in milliseconds. Speedups are medians of per-round DuckDB / ZeroLang times. The remaining columns give median whole-guest CPU time in milliseconds and the number of calls reporting block reads, ZeroLang first. Guest reads can hit the host cache.

| Query | ZeroLang | DuckDB | Forward | Reverse | All | CPU | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 10.27 | 29.17 | 2.56× | 3.01× | 2.84× | 79.1 / 213.8 | 0 / 0 |
| Q8 grouped count | 3.17 | 29.35 | 9.16× | 9.93× | 9.64× | 21.5 / 188.8 | 0 / 0 |
| Q38 Title ranking | 12.39 | 34.00 | 2.22× | 2.88× | 2.61× | 57.9 / 140.9 | 0 / 0 |
| Q11 distinct users by model | 59.64 | 160.36 | 3.11× | 2.42× | 2.69× | 447.8 / 1117.3 | 0 / 0 |

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [checkpress47-a-load](checkpress47-a-load.csv) | 0 | 0 | 289 | 0 | 2,839 | 2,171 | [Before](checkpress47-a-load-start.txt) · [After](checkpress47-a-load-end.txt) |
| [checkpress47-b-load](checkpress47-b-load.csv) | 0 | 0 | 88 | 0 | 2,693 | 1,353 | [Before](checkpress47-b-load-start.txt) · [After](checkpress47-b-load-end.txt) |

[checkpress47-a](checkpress47-a.csv) · [checkpress47-b](checkpress47-b.csv)

## Guest pressure by call

Each pair shows the median across all calls followed by the value from the slowest wall-clock call for that engine and query. The two engines can have different slowest passes. A and B identify the query order. Numbers do not include warmups. A dash indicates a missing kernel counter. No calls are removed or adjusted.

CPU time adds all eight workers and other tasks in the guest cgroup. Timing and resource snapshots bracket the same call, with the extra samples just outside the clock. Block reads can hit the host cache. Faults, scans, pages reclaimed and refaults use Linux cgroup counters, which may update in batches. Pressure counts milliseconds when at least one task in the cgroup was waiting for the resource. These waits can overlap. Memory figures describe the instant just before the call. DuckDB stays open during ZeroLang execution.

### Time and reads

| Query | Engine | Slowest | Wall ms | User ms | Kernel ms | Read MB | Major faults | Memory wait ms | I/O wait ms | CPU wait ms |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | ZeroLang | A1 | 10.3 / 12.3 | 70.3 / 75.8 | 17.4 / 18.8 | 0.0 / 0.0 | 0 / 0 | — | — | — |
| NYC taxi | DuckDB | B2 | 29.2 / 31.5 | 185.6 / 195.3 | 37.8 / 37.3 | 0.0 / 0.0 | 0 / 0 | — | — | — |
| Q8 grouped count | ZeroLang | A1 | 3.2 / 3.7 | 14.5 / 17.8 | 8.7 / 8.4 | 0.0 / 0.0 | 0 / 0 | — | — | — |
| Q8 grouped count | DuckDB | A1 | 29.4 / 36.6 | 164.9 / 201.9 | 28.9 / 42.9 | 0.0 / 0.0 | 0 / 0 | — | — | — |
| Q38 Title ranking | ZeroLang | A1 | 12.4 / 19.4 | 36.3 / 50.8 | 25.3 / 40.6 | 0.0 / 0.0 | 0 / 0 | — | — | — |
| Q38 Title ranking | DuckDB | B1 | 34.0 / 38.8 | 128.9 / 135.9 | 20.0 / 39.1 | 0.0 / 0.0 | 0 / 0 | — | — | — |
| Q11 distinct users by model | ZeroLang | B2 | 59.6 / 65.9 | 325.8 / 399.6 | 105.3 / 94.8 | 0.0 / 0.0 | 0 / 0 | — | — | — |
| Q11 distinct users by model | DuckDB | B1 | 160.4 / 187.6 | 921.9 / 1,067.6 | 196.4 / 382.7 | 0.0 / 0.0 | 0 / 0 | — | — | — |

### Memory

| Query | Engine | Slowest | DuckDB RSS MB | Anon MB | File MB | Faults | Scanned | Direct scan | Reclaimed | File refaults |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | ZeroLang | A1 | 568 / 613 | 537 / 581 | 3,139 / 3,139 | 4,608 / 4,561 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| NYC taxi | DuckDB | B2 | 552 / 558 | 520 / 526 | 3,139 / 3,139 | 167 / 126 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Q8 grouped count | ZeroLang | A1 | 568 / 613 | 537 / 581 | 3,139 / 3,139 | 1,277 / 1,406 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Q8 grouped count | DuckDB | A1 | 541 / 499 | 510 / 467 | 3,139 / 3,139 | 1,790 / 1,711 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Q38 Title ranking | ZeroLang | A1 | 568 / 613 | 537 / 581 | 3,139 / 3,139 | 14,117 / 14,111 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Q38 Title ranking | DuckDB | B1 | 535 / 583 | 503 / 551 | 3,139 / 3,139 | 4,705 / 5,637 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Q11 distinct users by model | ZeroLang | B2 | 568 / 524 | 537 / 492 | 3,139 / 3,139 | 34,903 / 34,998 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| Q11 distinct users by model | DuckDB | B1 | 489 / 464 | 457 / 432 | 3,139 / 3,139 | 30,488 / 32,397 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

[checkpress47-a snapshots](checkpress47-a-pressure.csv) · [checkpress47-b snapshots](checkpress47-b-pressure.csv)
