# Reusing private record pages across changes of query

The Apple guest ran 14 queries per pass and 24 passes per engine. One block contains two consecutive passes per reader, using a new session at the start of each pair. Each of six blocks per direction assigns a different seat to each reader. Every ordered pair occurs exactly once within those blocks. B reverses the query list and the seat pattern. A single eight-thread DuckDB runs throughout each direction. Its warmup answers match the archived results. Every timed row is checked.

The CLI reader starts afresh on every call. All four resident readers open the inputs and compute results anew, discarding slots and rankings between queries. These are trusted, single-client experiments. The reference for session savings is `channel-hard`. 
The [controlled inheritance test](idle48.md) isolates the cost of the preceding query.

Elapsed times include setup, execution, output and cleanup. Session shutdown is charged to the final query of the second pass. Summed time uses independent medians by query. Pass ratios use the totals for each round. Gap is time above half the DuckDB sum. A positive saving favors the indicated reader. Each two-pass session counts once in the session comparison.

| Order | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× | Session speedup | Session saving ms | Sessions won |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | v47 | 1.887× | 1.671× | 578.26 | 966.47 | +95.03 | 1.652× | 1/12 | 1.065× | +100.60 | 4/6 |
| A | channel-hard | 1.740× | 1.596× | 605.48 | 966.47 | +122.25 | 1.539× | 0/12 | 1.000× | +0.00 | 0/6 |
| A | channel-keys | 1.761× | 1.779× | 543.25 | 966.47 | +60.01 | 1.788× | 2/12 | 1.175× | +191.25 | 5/6 |
| A | channel-advice | 1.744× | 1.746× | 553.48 | 966.47 | +70.24 | 1.726× | 2/12 | 1.161× | +166.41 | 4/6 |
| A | channel-idle | 1.998× | 1.894× | 510.19 | 966.47 | +26.96 | 1.870× | 4/12 | 1.294× | +302.11 | 6/6 |
| B | v47 | 1.971× | 1.777× | 546.11 | 970.18 | +61.02 | 1.699× | 2/12 | 1.097× | +109.15 | 5/6 |
| B | channel-hard | 1.852× | 1.635× | 593.35 | 970.18 | +108.26 | 1.646× | 2/12 | 1.000× | +0.00 | 0/6 |
| B | channel-keys | 1.915× | 1.777× | 546.04 | 970.18 | +60.95 | 1.736× | 2/12 | 1.023× | +24.80 | 4/6 |
| B | channel-advice | 1.967× | 1.868× | 519.24 | 970.18 | +34.15 | 1.930× | 5/12 | 1.127× | +142.77 | 5/6 |
| B | channel-idle | 2.107× | 1.996× | 485.96 | 970.18 | +0.87 | 1.934× | 5/12 | 1.164× | +172.74 | 4/6 |
| Both | v47 | 1.909× | 1.704× | 556.92 | 949.12 | +82.36 | 1.665× | 3/24 | 1.082× | +109.15 | 9/12 |
| Both | channel-hard | 1.784× | 1.602× | 592.28 | 949.12 | +117.72 | 1.604× | 2/24 | 1.000× | +0.00 | 0/12 |
| Both | channel-keys | 1.773× | 1.721× | 551.44 | 949.12 | +76.89 | 1.768× | 4/24 | 1.087× | +92.24 | 9/12 |
| Both | channel-advice | 1.767× | 1.768× | 536.96 | 949.12 | +62.40 | 1.753× | 7/24 | 1.127× | +142.77 | 9/12 |
| Both | channel-idle | 2.076× | 1.941× | 488.98 | 949.12 | +14.42 | 1.874× | 9/24 | 1.218× | +218.95 | 10/12 |

## Memory and CPU per pass

RSS is the median of the largest reader RSS after a reply in each pass. Reclaimable pages can still count. A CLI reader has already exited. CPU, system time, read bytes and faults include the guest cgroup during calls. They omit final shutdown. A dash in the last column means the process continues or already exited.

| Reader | Pass | Total ms | Median vs DuckDB | CPU ms | System ms | Reads MiB | Faults | RSS MiB | Exit ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| duck | 1 | 1060.79 | 1.000× | 7054.6 | 853.5 | 0.0 | 277,582 | 1145.7 | — |
| duck | 2 | 951.17 | 1.000× | 6341.7 | 674.2 | 0.0 | 192,298 | 1148.6 | — |
| v47 | 1 | 589.58 | 1.687× | 3565.5 | 813.0 | 0.0 | 549,974 | — | — |
| v47 | 2 | 558.40 | 1.656× | 3415.0 | 686.9 | 0.0 | 550,516 | — | — |
| channel-hard | 1 | 616.97 | 1.713× | 3843.1 | 859.8 | 0.0 | 547,390 | 0.1 | — |
| channel-hard | 2 | 622.62 | 1.516× | 3927.5 | 827.6 | 0.0 | 547,207 | 0.1 | 0.30 |
| channel-keys | 1 | 515.84 | 1.932× | 3314.5 | 593.8 | 0.0 | 368,210 | 341.2 | — |
| channel-keys | 2 | 601.43 | 1.589× | 3759.0 | 788.9 | 0.0 | 367,836 | 341.3 | 9.58 |
| channel-advice | 1 | 567.03 | 1.924× | 3565.1 | 642.3 | 0.0 | 367,526 | 341.2 | — |
| channel-advice | 2 | 563.41 | 1.726× | 3446.2 | 697.0 | 0.0 | 367,528 | 341.2 | 9.59 |
| channel-idle | 1 | 527.23 | 1.897× | 3384.4 | 573.1 | 0.0 | 368,547 | 341.2 | — |
| channel-idle | 2 | 501.84 | 1.874× | 3116.5 | 452.8 | 0.0 | 280,944 | 341.3 | 10.78 |

## Relative to the final reader

A speedup above one favors the last reader. Each session has two lists. Deltas subtract the indicated reader from the final reader. Negative fault counts indicate fewer faults. Child faults come from the coordinator’s [waited-for processes](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html). They exclude activity in other guest processes. Read volume includes the whole guest cgroup. The range omits each session pair in turn. The primary result includes all observations.

| Reference | Order | Speedup | Range | Wins | Saved ms | Minor delta | Major delta | Read MiB delta |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| channel-hard | A | 1.294× | 1.245–1.342× | 6/6 | +302.11 | -445,100 | +0 | +0.0 |
| channel-hard | B | 1.164× | 1.161–1.167× | 4/6 | +172.74 | -445,238 | +0 | +0.0 |
| channel-hard | BOTH | 1.218× | 1.190–1.245× | 10/12 | +218.95 | -445,149 | +0 | +0.0 |
| channel-keys | A | 1.048× | 1.045–1.050× | 4/6 | +48.42 | -86,086 | +0 | +0.0 |
| channel-keys | B | 1.169× | 1.159–1.180× | 4/6 | +166.34 | -86,284 | +0 | +0.0 |
| channel-keys | BOTH | 1.087× | 1.050–1.124× | 8/12 | +87.25 | -86,284 | +0 | +0.0 |
| channel-advice | A | 1.095× | 0.985–1.206× | 3/6 | +97.39 | -86,330 | +0 | +0.0 |
| channel-advice | B | 0.985× | 0.965–1.006× | 3/6 | -15.03 | -85,958 | +0 | +0.0 |
| channel-advice | BOTH | 0.996× | 0.985–1.006× | 6/12 | -4.28 | -85,978 | +0 | +0.0 |

## Per-query medians in milliseconds

| Query | duck | v47 | channel-hard | channel-keys | channel-advice | channel-idle |
|---|---:|---:|---:|---:|---:|---:|
| Users by OS | 37.45 | 18.45 | 18.62 | 19.85 | 20.93 | 19.88 |
| Users by agent | 36.26 | 18.79 | 19.57 | 19.10 | 19.00 | 18.82 |
| Users by language | 45.40 | 20.06 | 19.89 | 20.07 | 20.04 | 19.78 |
| Users by campaign source | 12.81 | 8.56 | 8.98 | 8.86 | 8.84 | 8.74 |
| Top titles by users | 274.58 | 129.63 | 133.35 | 131.38 | 123.64 | 118.49 |
| Country and OS | 23.90 | 22.54 | 24.23 | 19.73 | 20.86 | 18.90 |
| Minor version and OS | 24.33 | 25.26 | 26.91 | 24.98 | 24.24 | 25.73 |
| Original URL and search engine | 105.83 | 101.74 | 102.76 | 81.82 | 86.64 | 77.38 |
| Distinct original URLs | 94.83 | 75.94 | 83.07 | 62.23 | 56.14 | 53.85 |
| Distinct titles | 134.19 | 88.50 | 101.25 | 84.00 | 77.45 | 78.91 |
| Distinct campaigns | 7.24 | 1.98 | 2.09 | 1.91 | 1.81 | 1.83 |
| Distinct client addresses | 30.84 | 10.04 | 10.73 | 10.51 | 10.74 | 10.22 |
| Referer contains www. | 95.66 | 29.83 | 33.58 | 42.63 | 42.75 | 30.23 |
| Original URL starts with https:// | 25.80 | 5.59 | 7.24 | 24.38 | 23.88 | 6.23 |

[Drivers](idleOther48-drivers.sha256) · [Evidence](idleOther48-evidence.sha256)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [idleOther48-a-load](idleOther48-a-load.csv) | 133 | 0 | 1,024 | 12 | 31,856 | 32,339 | [Before](idleOther48-a-load-start.txt) · [After](idleOther48-a-load-end.txt) |
| [idleOther48-b-load](idleOther48-b-load.csv) | 29 | 0 | 1,121 | 12 | 30,943 | 29,801 | [Before](idleOther48-b-load-start.txt) · [After](idleOther48-b-load-end.txt) |
