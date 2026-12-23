# Complete list per engine · v47 · 18 queries

Each engine visits every query once before switching. 12 measured rounds per query, plus one warmup list per engine in each direction. The first engine alternates by round. The second campaign reverses query order. One DuckDB 2.0.1 process stays open per direction, with eight threads. Each ZeroLang call starts a new process with the same CPU budget. Times include output. Query setup and validation are outside the timer. Every result matches the original 18-query run. The guest keeps its page cache between queries and sweeps. Disk reads are allowed. This test is separate from the published back-to-back comparisons.

Each summed speedup uses a sum of per-query medians. The sweep column instead gives the median of the complete time ratios for corresponding passes. A positive gap is the time ZeroLang must save to take half of DuckDB’s summed time. The 14 and four are subsets of the same passes.

| Direction | Queries | Geometric | ZeroLang ms | DuckDB ms | Summed | Gap ms | Sweep | Sweeps ≥ 2× |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Forward | All | 2.65× | 4795.42 | 8852.55 | 1.85× | +369.15 | 1.93× | 2/6 |
| Forward | Original 14 | 2.96× | 3108.80 | 5629.98 | 1.81× | +293.82 | 2.06× | 4/6 |
| Forward | Added four | 1.79× | 1686.62 | 3222.57 | 1.91× | +75.33 | 1.87× | 3/6 |
| Reverse | All | 3.15× | 3653.84 | 8872.79 | 2.43× | -782.56 | 2.23× | 3/6 |
| Reverse | Original 14 | 3.44× | 2236.09 | 5409.02 | 2.42× | -468.42 | 2.21× | 3/6 |
| Reverse | Added four | 2.33× | 1417.75 | 3463.78 | 2.44× | -314.14 | 2.28× | 5/6 |
| Both | All | 2.84× | 4270.02 | 8902.94 | 2.08× | -181.45 | 1.93× | 5/12 |
| Both | Original 14 | 3.14× | 2653.52 | 5514.39 | 2.08× | -103.68 | 2.06× | 7/12 |
| Both | Added four | 1.99× | 1616.51 | 3388.55 | 2.10× | -77.77 | 2.07× | 8/12 |

## Paired queries

Engine medians in milliseconds. Speedups are medians of per-round DuckDB / ZeroLang times. The remaining columns give median whole-guest CPU time in milliseconds and the number of calls reporting block reads, ZeroLang first. Guest reads can hit the host cache.

| Query | ZeroLang | DuckDB | Forward | Reverse | All | CPU | Reads |
|---|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 30.04 | 102.44 | 3.58× | 2.30× | 2.64× | 167.8 / 562.7 | 8 / 12 |
| Hits regions | 8.15 | 17.06 | 1.83× | 2.64× | 1.94× | 41.5 / 95.3 | 7 / 12 |
| SF10 lineitem | 117.73 | 220.20 | 2.02× | 3.08× | 2.12× | 647.9 / 1641.4 | 11 / 12 |
| Q2 count | 7.14 | 49.39 | 5.71× | 8.06× | 7.32× | 33.7 / 308.4 | 6 / 4 |
| Q8 grouped count | 3.77 | 69.07 | 10.84× | 16.07× | 12.63× | 25.4 / 384.7 | 4 / 5 |
| URL nonempty | 31.36 | 150.17 | 5.60× | 5.46× | 5.46× | 87.9 / 1014.4 | 11 / 12 |
| Title nonempty | 69.33 | 160.16 | 3.10× | 2.90× | 2.90× | 387.6 / 967.0 | 12 / 12 |
| Model nonempty | 1.83 | 7.76 | 3.24× | 4.57× | 3.96× | 5.8 / 32.3 | 11 / 7 |
| Q37 URL ranking | 38.55 | 77.96 | 1.69× | 2.07× | 1.96× | 186.1 / 313.2 | 9 / 7 |
| Q38 Title ranking | 14.79 | 49.58 | 2.81× | 3.59× | 3.06× | 70.1 / 204.4 | 11 / 9 |
| Q5 distinct users | 160.15 | 556.84 | 4.05× | 3.31× | 3.83× | 1034.1 / 4183.7 | 6 / 9 |
| Q6 distinct phrases | 365.54 | 657.35 | 1.45× | 1.88× | 1.72× | 2592.2 / 4926.9 | 8 / 2 |
| Q13 phrase ranking | 447.32 | 610.85 | 1.79× | 1.49× | 1.79× | 3352.3 / 4693.6 | 7 / 5 |
| Q21 URL contains | 1357.81 | 2785.56 | 1.73× | 2.66× | 2.02× | 6612.7 / 20647.7 | 12 / 12 |
| Q9 distinct users by region | 416.98 | 553.17 | 1.19× | 2.59× | 1.32× | 2713.8 / 4238.0 | 11 / 12 |
| Q11 distinct users by model | 74.43 | 197.08 | 2.38× | 2.49× | 2.49× | 466.2 / 1443.4 | 11 / 12 |
| Q14 distinct users by phrase | 569.49 | 1687.56 | 3.09× | 2.34× | 2.65× | 4039.0 / 13078.4 | 9 / 11 |
| Q15 engine and phrase ranking | 555.60 | 950.74 | 1.18× | 1.94× | 1.81× | 3939.0 / 7109.6 | 12 / 12 |

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [press47-a-load](press47-a-load.csv) | 18 | 0 | 15,440 | 22 | 137,459 | 136,085 | [Before](press47-a-load-start.txt) · [After](press47-a-load-end.txt) |
| [press47-b-load](press47-b-load.csv) | 33 | 0 | 12,326 | 19 | 134,222 | 132,384 | [Before](press47-b-load-start.txt) · [After](press47-b-load-end.txt) |

[press47-a](press47-a.csv) · [press47-b](press47-b.csv)

## Guest pressure by call

Each pair shows the median across all calls followed by the value from the slowest wall-clock call for that engine and query. The two engines can have different slowest passes. A and B identify the query order. Numbers do not include warmups. A dash indicates a missing kernel counter. No calls are removed or adjusted.

CPU time adds all eight workers and other tasks in the guest cgroup. Timing and resource snapshots bracket the same call, with the extra samples just outside the clock. Block reads can hit the host cache. Faults, scans, pages reclaimed and refaults use Linux cgroup counters, which may update in batches. Pressure counts milliseconds when at least one task in the cgroup was waiting for the resource. These waits can overlap. Memory figures describe the instant just before the call. DuckDB stays open during ZeroLang execution.

### Time and reads

| Query | Engine | Slowest | Wall ms | User ms | Kernel ms | Read MB | Major faults | Memory wait ms | I/O wait ms | CPU wait ms |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | ZeroLang | A1 | 30.0 / 76.5 | 140.3 / 136.7 | 19.2 / 32.0 | 3.2 / 94.6 | 0 / 25 | — | — | — |
| NYC taxi | DuckDB | B6 | 102.4 / 533.9 | 333.9 / 2,529.9 | 169.4 / 1,228.4 | 51.3 / 54.8 | 0 / 0 | — | — | — |
| Hits regions | ZeroLang | A4 | 8.1 / 14.3 | 37.1 / 40.1 | 5.2 / 9.0 | 0.1 / 6.1 | 0 / 20 | — | — | — |
| Hits regions | DuckDB | A4 | 17.1 / 115.2 | 77.1 / 396.0 | 18.5 / 107.3 | 3.2 / 6.5 | 0 / 0 | — | — | — |
| SF10 lineitem | ZeroLang | B1 | 117.7 / 319.5 | 574.3 / 2,460.3 | 73.4 / 76.9 | 68.4 / 0.0 | 2 / 0 | — | — | — |
| SF10 lineitem | DuckDB | A4 | 220.2 / 1,138.9 | 1,061.1 / 4,148.0 | 557.6 / 2,520.1 | 178.3 / 362.2 | 0 / 0 | — | — | — |
| Q2 count | ZeroLang | A2 | 7.1 / 17.3 | 24.8 / 72.0 | 16.5 / 21.2 | 0.0 / 0.0 | 0 / 1 | — | — | — |
| Q2 count | DuckDB | A2 | 49.4 / 223.5 | 245.7 / 886.4 | 43.1 / 644.8 | 0.0 / 76.4 | 0 / 0 | — | — | — |
| Q8 grouped count | ZeroLang | A2 | 3.8 / 11.5 | 23.1 / 34.7 | 7.1 / 38.8 | 0.0 / 0.0 | 0 / 0 | — | — | — |
| Q8 grouped count | DuckDB | A4 | 69.1 / 217.0 | 278.0 / 780.0 | 56.7 / 281.1 | 0.0 / 0.0 | 0 / 0 | — | — | — |
| URL nonempty | ZeroLang | A2 | 31.4 / 84.1 | 40.3 / 133.1 | 39.5 / 156.8 | 46.2 / 195.1 | 0 / 16 | — | — | — |
| URL nonempty | DuckDB | A4 | 150.2 / 261.4 | 428.6 / 668.2 | 540.3 / 971.2 | 80.2 / 224.7 | 0 / 0 | — | — | — |
| Title nonempty | ZeroLang | A1 | 69.3 / 359.8 | 317.0 / 373.6 | 76.1 / 495.1 | 111.2 / 272.0 | 0 / 6,095 | — | — | — |
| Title nonempty | DuckDB | A5 | 160.2 / 598.9 | 542.4 / 1,227.5 | 451.5 / 3,321.8 | 121.3 / 138.4 | 0 / 0 | — | — | — |
| Model nonempty | ZeroLang | A6 | 1.8 / 10.4 | 5.9 / 6.0 | 1.5 / 10.8 | 0.2 / 0.3 | 2 / 3 | — | — | — |
| Model nonempty | DuckDB | A2 | 7.8 / 51.8 | 29.2 / 202.4 | 4.2 / 19.1 | 0.1 / 0.0 | 0 / 0 | — | — | — |
| Q37 URL ranking | ZeroLang | A5 | 38.5 / 58.2 | 112.7 / 187.7 | 61.2 / 74.8 | 0.5 / 0.4 | 0 / 1 | — | — | — |
| Q37 URL ranking | DuckDB | A2 | 78.0 / 228.1 | 230.5 / 563.0 | 79.7 / 420.9 | 9.3 / 93.7 | 0 / 1 | — | — | — |
| Q38 Title ranking | ZeroLang | A3 | 14.8 / 23.0 | 40.4 / 46.1 | 33.4 / 50.4 | 13.6 / 17.1 | 0 / 0 | — | — | — |
| Q38 Title ranking | DuckDB | A2 | 49.6 / 62.4 | 159.8 / 203.7 | 46.7 / 84.4 | 15.0 / 18.2 | 0 / 0 | — | — | — |
| Q5 distinct users | ZeroLang | B3 | 160.2 / 388.4 | 760.9 / 2,573.5 | 236.7 / 234.2 | 0.3 / 8.1 | 0 / 0 | — | — | — |
| Q5 distinct users | DuckDB | A1 | 556.8 / 1,259.3 | 3,345.2 / 7,181.9 | 816.6 / 1,813.4 | 19.8 / 0.0 | 0 / 0 | — | — | — |
| Q6 distinct phrases | ZeroLang | A5 | 365.5 / 1,095.8 | 1,982.6 / 6,894.2 | 536.7 / 1,508.8 | 0.1 / 0.0 | 0 / 0 | — | — | — |
| Q6 distinct phrases | DuckDB | B6 | 657.3 / 1,383.4 | 3,822.1 / 7,573.6 | 793.6 / 2,344.3 | 0.0 / 7.2 | 0 / 2 | — | — | — |
| Q13 phrase ranking | ZeroLang | B3 | 447.3 / 1,386.1 | 2,251.4 / 7,031.6 | 839.9 / 3,509.1 | 0.0 / 1.5 | 0 / 1 | — | — | — |
| Q13 phrase ranking | DuckDB | A6 | 610.9 / 1,978.6 | 3,697.2 / 12,470.8 | 1,062.1 / 2,967.0 | 0.0 / 0.0 | 0 / 0 | — | — | — |
| Q21 URL contains | ZeroLang | A3 | 1,357.8 / 2,305.9 | 5,098.4 / 10,753.4 | 849.7 / 1,519.3 | 1,090.2 / 1,214.0 | 452 / 665 | — | — | — |
| Q21 URL contains | DuckDB | B2 | 2,785.6 / 3,751.4 | 13,181.0 / 16,644.0 | 7,467.9 / 11,328.7 | 2,376.0 / 2,131.8 | 1 / 1 | — | — | — |
| Q9 distinct users by region | ZeroLang | A3 | 417.0 / 1,302.0 | 1,534.7 / 3,939.7 | 1,065.7 / 4,745.1 | 52.2 / 215.0 | 4 / 66 | — | — | — |
| Q9 distinct users by region | DuckDB | B4 | 553.2 / 951.0 | 3,792.3 / 6,100.6 | 539.7 / 792.9 | 9.5 / 45.4 | 0 / 0 | — | — | — |
| Q11 distinct users by model | ZeroLang | B5 | 74.4 / 263.7 | 351.1 / 1,581.9 | 126.3 / 382.0 | 5.5 / 0.7 | 38 / 12 | — | — | — |
| Q11 distinct users by model | DuckDB | B5 | 197.1 / 701.4 | 1,126.2 / 2,738.9 | 282.6 / 2,555.6 | 9.2 / 1.4 | 0 / 0 | — | — | — |
| Q14 distinct users by phrase | ZeroLang | B5 | 569.5 / 3,391.9 | 2,949.5 / 19,100.3 | 943.9 / 5,868.0 | 9.6 / 0.0 | 0 / 0 | — | — | — |
| Q14 distinct users by phrase | DuckDB | B5 | 1,687.6 / 4,087.3 | 9,783.6 / 24,755.5 | 2,903.7 / 6,912.9 | 76.5 / 135.7 | 0 / 0 | — | — | — |
| Q15 engine and phrase ranking | ZeroLang | B5 | 555.6 / 1,640.2 | 3,220.4 / 7,930.6 | 746.5 / 3,727.2 | 10.8 / 9.3 | 5 / 105 | — | — | — |
| Q15 engine and phrase ranking | DuckDB | B1 | 950.7 / 3,358.0 | 5,912.4 / 16,096.1 | 1,153.0 / 9,501.3 | 19.6 / 21.7 | 1 / 0 | — | — | — |

### Memory

| Query | Engine | Slowest | DuckDB RSS MB | Anon MB | File MB | Faults | Scanned | Direct scan | Reclaimed | File refaults |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | ZeroLang | A1 | 1,045 / 1,708 | 1,037 / 1,691 | 3,512 / 2,979 | 4,656 / 5,246 | 0 / 0 | 0 / 0 | 0 / 0 | 774 / 23,094 |
| NYC taxi | DuckDB | B6 | 1,124 / 621 | 1,113 / 610 | 3,552 / 4,020 | 1,306 / 4,082 | 0 / 0 | 0 / 0 | 0 / 0 | 12,524 / 13,383 |
| Hits regions | ZeroLang | A4 | 1,045 / 1,565 | 1,037 / 1,558 | 3,512 / 2,573 | 2,922 / 3,047 | 0 / 0 | 0 / 0 | 0 / 0 | 24 / 1,497 |
| Hits regions | DuckDB | A4 | 750 / 872 | 741 / 861 | 3,550 / 2,667 | 104 / 149 | 0 / 0 | 0 / 0 | 0 / 0 | 770 / 1,575 |
| SF10 lineitem | ZeroLang | B1 | 1,045 / 526 | 1,037 / 516 | 3,489 / 4,038 | 8,850 / 8,450 | 0 / 0 | 0 / 0 | 0 / 0 | 16,693 / 0 |
| SF10 lineitem | DuckDB | A4 | 791 / 870 | 782 / 859 | 3,482 / 2,673 | 3,804 / 10,902 | 0 / 0 | 0 / 0 | 0 / 0 | 43,534 / 88,427 |
| Q2 count | ZeroLang | A2 | 1,045 / 1,666 | 1,037 / 1,656 | 3,571 / 2,509 | 2,480 / 2,770 | 340 / 8,238 | 0 / 0 | 340 / 8,206 | 2 / 4 |
| Q2 count | DuckDB | A2 | 824 / 892 | 811 / 881 | 3,482 / 2,839 | 3,692 / 8,404 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 18,648 |
| Q8 grouped count | ZeroLang | A2 | 1,045 / 1,666 | 1,037 / 1,656 | 3,571 / 2,475 | 1,166 / 1,142 | 304 / 4,118 | 0 / 0 | 304 / 4,118 | 0 / 0 |
| Q8 grouped count | DuckDB | A4 | 944 / 366 | 936 / 355 | 3,398 / 3,236 | 3,942 / 5,653 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| URL nonempty | ZeroLang | A2 | 1,045 / 1,666 | 1,037 / 1,656 | 3,568 / 2,458 | 5,598 / 5,388 | 304 / 19,288 | 0 / 0 | 304 / 19,288 | 11,288 / 47,623 |
| URL nonempty | DuckDB | A4 | 1,018 / 369 | 1,007 / 358 | 3,359 / 3,236 | 15,740 / 46,709 | 3 / 0 | 0 / 0 | 0 / 0 | 19,586 / 54,866 |
| Title nonempty | ZeroLang | A1 | 1,045 / 1,673 | 1,037 / 1,656 | 3,652 / 3,409 | 8,276 / 13,976 | 0 / 54,389 | 0 / 11,491 | 0 / 54,389 | 27,156 / 66,415 |
| Title nonempty | DuckDB | A5 | 834 / 480 | 823 / 469 | 3,380 / 3,286 | 46,911 / 56,362 | 0 / 0 | 0 / 0 | 0 / 0 | 29,618 / 33,790 |
| Model nonempty | ZeroLang | A6 | 1,045 / 1,579 | 1,037 / 1,571 | 3,677 / 3,385 | 418 / 418 | 0 / 0 | 0 / 0 | 0 / 0 | 48 / 72 |
| Model nonempty | DuckDB | A2 | 857 / 853 | 842 / 841 | 3,393 / 3,352 | 10 / 6 | 0 / 0 | 0 / 0 | 0 / 0 | 26 / 0 |
| Q37 URL ranking | ZeroLang | A5 | 1,045 / 1,579 | 1,037 / 1,571 | 3,673 / 2,946 | 25,079 / 25,057 | 647 / 0 | 0 / 0 | 600 / 0 | 118 / 91 |
| Q37 URL ranking | DuckDB | A2 | 895 / 853 | 886 / 841 | 3,391 / 3,352 | 12,935 / 22,681 | 0 / 0 | 0 / 0 | 0 / 0 | 2,265 / 22,868 |
| Q38 Title ranking | ZeroLang | A3 | 1,045 / 1,716 | 1,037 / 1,703 | 3,646 / 3,218 | 14,188 / 14,183 | 1,092 / 6,157 | 0 / 0 | 1,092 / 6,157 | 3,310 / 4,186 |
| Q38 Title ranking | DuckDB | A2 | 1,016 / 864 | 1,003 / 851 | 3,386 / 3,445 | 4,228 / 3,974 | 0 / 0 | 0 / 0 | 0 / 0 | 3,670 / 4,454 |
| Q5 distinct users | ZeroLang | B3 | 1,045 / 259 | 1,037 / 251 | 3,658 / 4,190 | 77,792 / 77,801 | 3,675 / 0 | 0 / 0 | 3,675 / 0 | 70 / 1,978 |
| Q5 distinct users | DuckDB | A1 | 1,103 / 968 | 1,092 / 936 | 3,338 / 3,572 | 35,658 / 68,473 | 0 / 0 | 0 / 0 | 0 / 0 | 4,832 / 0 |
| Q6 distinct phrases | ZeroLang | A5 | 1,045 / 1,579 | 1,037 / 1,571 | 3,592 / 3,044 | 193,928 / 193,924 | 2,224 / 159,059 | 0 / 0 | 2,224 / 38,760 | 29 / 0 |
| Q6 distinct phrases | DuckDB | B6 | 1,285 / 1,671 | 1,266 / 1,662 | 3,361 / 3,271 | 115,071 / 81,982 | 1,124 / 7,103 | 0 / 0 | 1,124 / 7,103 | 0 / 1,752 |
| Q13 phrase ranking | ZeroLang | B3 | 1,048 / 259 | 1,037 / 251 | 3,446 / 4,207 | 194,026 / 194,083 | 10,738 / 3,619 | 0 / 0 | 10,738 / 3,619 | 2 / 357 |
| Q13 phrase ranking | DuckDB | A6 | 1,220 / 1,498 | 1,210 / 1,487 | 3,690 / 2,871 | 149,614 / 93,767 | 93,574 / 1,761 | 3,613 / 0 | 93,574 / 1,761 | 0 / 0 |
| Q21 URL contains | ZeroLang | A3 | 1,048 / 1,568 | 1,037 / 1,558 | 3,239 / 2,897 | 47,988 / 47,954 | 93,900 / 195,558 | 536 / 1,073 | 88,460 / 160,063 | 266,156 / 296,387 |
| Q21 URL contains | DuckDB | B2 | 1,315 / 894 | 1,306 / 884 | 3,253 / 3,045 | 282,464 / 311,545 | 416,678 / 319,396 | 15,110 / 9,258 | 402,131 / 302,662 | 579,759 / 520,442 |
| Q9 distinct users by region | ZeroLang | A3 | 1,053 / 1,568 | 1,042 / 1,558 | 3,543 / 3,455 | 200,424 / 200,718 | 80,344 / 199,029 | 1,825 / 8,282 | 80,340 / 198,187 | 12,756 / 52,495 |
| Q9 distinct users by region | DuckDB | B4 | 1,104 / 1,601 | 1,092 / 1,592 | 3,638 / 3,418 | 71,782 / 24,814 | 6,781 / 0 | 0 / 0 | 6,781 / 0 | 2,322 / 11,090 |
| Q11 distinct users by model | ZeroLang | B5 | 1,053 / 524 | 1,042 / 515 | 3,246 / 3,622 | 35,052 / 35,101 | 6,948 / 5,359 | 0 / 0 | 6,948 / 5,359 | 1,340 / 170 |
| Q11 distinct users by model | DuckDB | B5 | 1,522 / 1,897 | 1,512 / 1,888 | 3,480 / 3,107 | 10,082 / 7,513 | 876 / 6,795 | 0 / 0 | 876 / 6,795 | 2,242 / 342 |
| Q14 distinct users by phrase | ZeroLang | B5 | 1,100 / 524 | 1,088 / 515 | 3,282 / 3,816 | 272,651 / 272,590 | 56,479 / 46,709 | 3,084 / 136 | 51,886 / 46,709 | 2,346 / 0 |
| Q14 distinct users by phrase | DuckDB | B5 | 1,276 / 1,649 | 1,264 / 1,641 | 3,657 / 3,386 | 268,554 / 169,302 | 184,260 / 97,024 | 7,602 / 1,158 | 154,939 / 97,024 | 16,438 / 33,124 |
| Q15 engine and phrase ranking | ZeroLang | B5 | 1,100 / 598 | 1,088 / 590 | 3,224 / 3,870 | 231,456 / 231,318 | 19,076 / 15,368 | 0 / 0 | 19,076 / 15,368 | 2,639 / 2,270 |
| Q15 engine and phrase ranking | DuckDB | B1 | 1,259 / 701 | 1,238 / 670 | 3,503 / 4,283 | 197,200 / 287,085 | 65,988 / 197,546 | 2,108 / 13,998 | 65,824 / 197,525 | 4,440 / 5,291 |

[press47-a snapshots](press47-a-pressure.csv) · [press47-b snapshots](press47-b-pressure.csv)
