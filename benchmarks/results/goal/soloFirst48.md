# Complete list per engine · direct-index-next · 18 queries

Each engine visits every query once before switching. 16 measured rounds per query, plus one warmup list per engine in each direction. The first engine alternates by round. The second campaign reverses query order. One DuckDB 2.0.1 process stays open per direction, with eight threads. Each ZeroLang call starts a new process with the same CPU budget. Times include output. Query setup and validation are outside the timer. Every result matches the original 18-query run. The guest keeps its page cache between queries and sweeps. Disk reads are allowed. This test is separate from the published back-to-back comparisons.

Each summed speedup uses a sum of per-query medians. The sweep column instead gives the median of the complete time ratios for corresponding passes. A positive gap is the time ZeroLang must save to take half of DuckDB’s summed time. The 14 and four are subsets of the same passes.

| Direction | Queries | Geometric | ZeroLang ms | DuckDB ms | Summed | Gap ms | Sweep | Sweeps ≥ 2× |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Forward | All | 2.24× | 4630.13 | 9815.56 | 2.12× | -277.65 | 2.23× | 5/8 |
| Forward | Original 14 | 2.30× | 2913.10 | 6692.56 | 2.30× | -433.18 | 2.40× | 4/8 |
| Forward | Added four | 2.02× | 1717.03 | 3123.00 | 1.82× | +155.53 | 2.20× | 4/8 |
| Reverse | All | 2.76× | 3264.26 | 7567.74 | 2.32× | -519.61 | 2.19× | 5/8 |
| Reverse | Original 14 | 2.93× | 1883.87 | 4874.80 | 2.59× | -553.54 | 2.79× | 6/8 |
| Reverse | Added four | 2.24× | 1380.40 | 2692.93 | 1.95× | +33.93 | 1.96× | 4/8 |
| Both | All | 2.56× | 3930.18 | 8289.05 | 2.11× | -214.34 | 2.23× | 10/16 |
| Both | Original 14 | 2.70× | 2463.66 | 5484.85 | 2.23× | -278.76 | 2.74× | 10/16 |
| Both | Added four | 2.13× | 1466.52 | 2804.21 | 1.91× | +64.42 | 2.02× | 8/16 |

## Paired queries

Engine medians in milliseconds. Speedups are medians of per-round DuckDB / ZeroLang times. The remaining columns give median whole-guest CPU time in milliseconds and the number of calls reporting block reads, ZeroLang first. Guest reads can hit the host cache.

| Query | ZeroLang | DuckDB | Forward | Reverse | All | CPU | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 55.80 | 73.61 | 1.09× | 1.48× | 1.19× | 129.8 / 382.2 | 16 / 16 |
| Hits regions | 9.82 | 12.68 | 1.70× | 1.79× | 1.70× | 36.7 / 68.6 | 16 / 16 |
| SF10 lineitem | 151.25 | 234.10 | 0.75× | 1.87× | 1.54× | 481.6 / 1577.0 | 16 / 16 |
| Q2 count | 6.27 | 42.29 | 5.40× | 7.18× | 7.09× | 29.7 / 245.3 | 7 / 6 |
| Q8 grouped count | 4.67 | 52.12 | 8.83× | 9.47× | 9.01× | 25.8 / 280.2 | 7 / 12 |
| URL nonempty | 37.51 | 112.73 | 1.97× | 4.35× | 3.29× | 87.1 / 567.9 | 16 / 16 |
| Title nonempty | 93.31 | 162.22 | 1.39× | 2.18× | 2.01× | 362.9 / 909.9 | 15 / 16 |
| Model nonempty | 1.78 | 6.39 | 3.22× | 3.71× | 3.52× | 5.4 / 25.3 | 14 / 10 |
| Q37 URL ranking | 36.22 | 69.86 | 1.67× | 2.27× | 2.07× | 165.4 / 283.1 | 13 / 14 |
| Q38 Title ranking | 16.29 | 45.19 | 1.88× | 3.17× | 2.77× | 73.4 / 188.1 | 14 / 16 |
| Q5 distinct users | 187.78 | 426.42 | 2.97× | 3.16× | 3.16× | 1201.9 / 3224.0 | 10 / 9 |
| Q6 distinct phrases | 288.89 | 689.83 | 2.99× | 2.02× | 2.30× | 2047.8 / 5215.8 | 8 / 3 |
| Q13 phrase ranking | 424.88 | 777.16 | 3.05× | 1.68× | 2.13× | 2818.3 / 5999.5 | 8 / 8 |
| Q21 URL contains | 1149.19 | 2780.24 | 2.41× | 3.71× | 2.63× | 5170.8 / 21281.9 | 16 / 16 |
| Q9 distinct users by region | 350.65 | 583.06 | 1.70× | 2.13× | 1.88× | 2141.5 / 4444.5 | 16 / 16 |
| Q11 distinct users by model | 83.70 | 194.52 | 2.53× | 2.96× | 2.85× | 480.1 / 1389.9 | 16 / 16 |
| Q14 distinct users by phrase | 512.65 | 1179.84 | 2.19× | 2.16× | 2.16× | 3494.3 / 9141.2 | 12 / 16 |
| Q15 engine and phrase ranking | 519.52 | 846.79 | 1.78× | 1.85× | 1.78× | 3691.0 / 6430.3 | 16 / 16 |

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [soloFirst48-a-load](soloFirst48-a-load.csv) | 3,711 | 4,573 | 20,375 | 28 | 248,298 | 244,702 | [Before](soloFirst48-a-load-start.txt) · [After](soloFirst48-a-load-end.txt) |
| [soloFirst48-b-load](soloFirst48-b-load.csv) | 237 | 0 | 18,772 | 22 | 141,614 | 140,752 | [Before](soloFirst48-b-load-start.txt) · [After](soloFirst48-b-load-end.txt) |

[soloFirst48-a](soloFirst48-a.csv) · [soloFirst48-b](soloFirst48-b.csv)
