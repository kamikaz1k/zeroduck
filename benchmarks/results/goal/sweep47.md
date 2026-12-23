# Complete list per engine · v47 · 18 queries

Each engine visits every query once before switching. 12 measured rounds per query, plus one warmup list per engine in each direction. The first engine alternates by round. The second campaign reverses query order. One DuckDB 2.0.1 process stays open per direction, with eight threads. Each ZeroLang call starts a new process with the same CPU budget. Times include output. Query setup and validation are outside the timer. Every result matches the original 18-query run. The guest keeps its page cache between queries and sweeps. Disk reads are allowed. This test is separate from the published back-to-back comparisons.

Each summed speedup uses a sum of per-query medians. The sweep column instead gives the median of the complete time ratios for corresponding passes. A positive gap is the time ZeroLang must save to take half of DuckDB’s summed time. The 14 and four are subsets of the same passes.

| Direction | Queries | Geometric | ZeroLang ms | DuckDB ms | Summed | Gap ms | Sweep | Sweeps ≥ 2× |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Forward | All | 2.43× | 3491.34 | 7704.70 | 2.21× | -361.01 | 2.36× | 4/6 |
| Forward | Original 14 | 2.57× | 1968.40 | 4637.09 | 2.36× | -350.15 | 2.36× | 5/6 |
| Forward | Added four | 2.00× | 1522.94 | 3067.60 | 2.01× | -10.86 | 2.37× | 3/6 |
| Reverse | All | 2.53× | 3490.16 | 8491.80 | 2.43× | -755.74 | 2.19× | 4/6 |
| Reverse | Original 14 | 2.64× | 2019.62 | 5149.64 | 2.55× | -555.19 | 2.21× | 3/6 |
| Reverse | Added four | 2.18× | 1470.53 | 3342.16 | 2.27× | -200.55 | 2.19× | 5/6 |
| Both | All | 2.39× | 3494.24 | 7798.30 | 2.23× | -404.91 | 2.33× | 8/12 |
| Both | Original 14 | 2.53× | 1974.41 | 4773.95 | 2.42× | -412.57 | 2.36× | 8/12 |
| Both | Added four | 1.95× | 1519.83 | 3024.35 | 1.99× | +7.66 | 2.19× | 8/12 |

## Paired queries

Engine medians in milliseconds. Speedups are medians of per-round DuckDB / ZeroLang times. The remaining columns give median whole-guest CPU time in milliseconds and the number of calls reporting block reads, ZeroLang first. Guest reads can hit the host cache.

| Query | ZeroLang | DuckDB | Forward | Reverse | All | CPU | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 63.25 | 112.97 | 1.87× | 1.41× | 1.53× | 133.5 / 456.0 | 10 / 12 |
| Hits regions | 11.10 | 15.51 | 1.32× | 2.00× | 1.65× | 37.0 / 79.8 | 10 / 12 |
| SF10 lineitem | 185.89 | 243.59 | 1.64× | 1.03× | 1.23× | 478.3 / 1461.0 | 12 / 12 |
| Q2 count | 7.27 | 40.12 | 6.11× | 5.73× | 5.73× | 33.2 / 245.4 | 7 / 6 |
| Q8 grouped count | 4.05 | 39.19 | 9.58× | 9.53× | 9.58× | 24.9 / 234.0 | 5 / 8 |
| URL nonempty | 35.59 | 91.76 | 3.25× | 1.54× | 2.32× | 92.4 / 591.9 | 12 / 12 |
| Title nonempty | 76.67 | 164.20 | 1.56× | 2.74× | 2.00× | 366.5 / 936.9 | 12 / 12 |
| Model nonempty | 1.97 | 6.09 | 3.28× | 4.05× | 3.42× | 6.1 / 23.9 | 10 / 7 |
| Q37 URL ranking | 36.03 | 81.47 | 2.03× | 2.37× | 2.17× | 180.3 / 349.5 | 8 / 9 |
| Q38 Title ranking | 16.44 | 47.66 | 2.61× | 2.68× | 2.64× | 73.7 / 183.3 | 10 / 11 |
| Q5 distinct users | 179.67 | 402.47 | 2.51× | 2.62× | 2.51× | 964.7 / 3041.7 | 8 / 6 |
| Q6 distinct phrases | 285.13 | 512.33 | 1.70× | 1.80× | 1.72× | 2037.8 / 3934.9 | 4 / 4 |
| Q13 phrase ranking | 308.43 | 709.28 | 2.23× | 2.90× | 2.23× | 2241.7 / 5288.9 | 7 / 7 |
| Q21 URL contains | 762.92 | 2307.33 | 2.84× | 3.48× | 2.97× | 4508.2 / 17148.4 | 12 / 12 |
| Q9 distinct users by region | 368.58 | 713.90 | 1.81× | 1.96× | 1.81× | 2209.0 / 5469.2 | 12 / 12 |
| Q11 distinct users by model | 76.52 | 170.46 | 2.12× | 2.17× | 2.12× | 452.9 / 1229.8 | 12 / 11 |
| Q14 distinct users by phrase | 547.82 | 1350.83 | 2.79× | 2.17× | 2.31× | 3654.9 / 10458.3 | 9 / 12 |
| Q15 engine and phrase ranking | 526.92 | 789.16 | 1.48× | 2.44× | 1.64× | 3689.5 / 6067.0 | 12 / 12 |

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [sweep47-a-load](sweep47-a-load.csv) | 58 | 0 | 23,416 | 22 | 104,480 | 103,577 | [Before](sweep47-a-load-start.txt) · [After](sweep47-a-load-end.txt) |
| [sweep47-b-load](sweep47-b-load.csv) | 31 | 0 | 13,883 | 27 | 101,007 | 100,799 | [Before](sweep47-b-load-start.txt) · [After](sweep47-b-load-end.txt) |

[sweep47-a](sweep47-a.csv) · [sweep47-b](sweep47-b.csv)
