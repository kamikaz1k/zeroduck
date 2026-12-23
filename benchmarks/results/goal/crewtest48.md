# Scaling from four to eight workers

All engines have access to the same eight virtual CPUs on local files. The trial readers differ only at the worker limit and the threshold for sharing row groups. ZeroLang starts afresh each time. One DuckDB 2.0.1 process per direction sets and reports the requested thread limit before each timed query. This is a worker diagnostic. Official panels keep DuckDB at eight threads throughout.

One warmup and 6 measured rounds per direction. Each of the six configurations visits every position equally often. Every predecessor other than itself occurs equally often within rounds. Query order, round order and seat order reverse. Every answer is compared with the archived reference. Geometric means give each query equal weight. Summed ratios use separate medians. These are repeated queries, so there is no whole-pass score. A ratio above one favors the first named engine. Guest resource totals sum per-query medians and may include background activity.

[Forward calls](crewtest48-a.csv) · [Reverse calls](crewtest48-b.csv) · [Checksums](crewtest48-evidence.sha256) · [Protocol](crewtest48-protocol.txt)

### Pilot

| Workers | ZeroLang ms | DuckDB ms | Matched geometric | Matched summed | vs DuckDB 8 summed | vs ZeroLang 8 summed | Queries beating 8 in both orders |
|---|---:|---:|---:|---:|---:|---:|---:|
| 4 | 505.50 | 775.64 | 2.118× | 1.534× | 1.469× | 1.008× | 0/7 |
| 6 | 397.76 | 673.36 | 2.246× | 1.693× | 1.867× | 1.281× | 1/7 |
| 8 | 509.33 | 742.51 | 2.276× | 1.458× | 1.458× | 1.000× | Control |

| Query | ZeroLang 4 ms | 6 ms | 8 ms | 4 vs 8 by order | 6 vs 8 by order | DuckDB 4 ms | 6 ms | 8 ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| taxi | 18.96 | 13.30 | 11.76 | 0.765× / 0.604× | 0.986× / 0.854× | 44.70 | 34.93 | 34.35 |
| adgroups | 5.02 | 3.92 | 3.73 | 0.720× / 0.792× | 0.926× / 1.063× | 45.24 | 37.30 | 36.82 |
| report-Q11-100 | 91.65 | 64.57 | 67.57 | 0.691× / 0.832× | 0.950× / 1.262× | 203.26 | 155.74 | 183.42 |
| original38 | 17.37 | 14.15 | 15.10 | 0.823× / 0.875× | 1.001× / 0.820× | 40.30 | 40.22 | 41.42 |
| check-pages | 200.92 | 148.26 | 215.01 | 0.752× / 1.224× | 1.086× / 1.388× | 192.97 | 187.78 | 204.37 |
| check-original | 138.81 | 119.74 | 160.26 | 0.770× / 1.209× | 0.851× / 1.455× | 211.74 | 182.36 | 204.73 |
| check-minor | 32.78 | 33.82 | 35.90 | 0.965× / 1.326× | 0.855× / 1.413× | 37.43 | 35.03 | 37.39 |

| Engine | Median CPU sum ms | Kernel ms | Throttled ms | Read MiB | Major faults | Page faults |
|---|---:|---:|---:|---:|---:|---:|
| crew-four | 1,642.8 | 408.9 | 0.0 | 0.0 | 0.0 | 277,862.0 |
| duck4 | 3,397.8 | 773.2 | 0.0 | 0.0 | 0.0 | 414,110.0 |
| crew-six | 1,826.4 | 463.2 | 0.0 | 0.0 | 0.0 | 290,722.0 |
| duck6 | 3,823.8 | 960.1 | 0.0 | 0.0 | 0.0 | 435,244.0 |
| direct-index-next | 3,229.2 | 1,294.0 | 0.0 | 0.0 | 0.0 | 303,393.5 |
| duck8 | 5,053.4 | 1,454.7 | 0.0 | 0.0 | 0.0 | 478,598.0 |

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [crewtest48-a-load](crewtest48-a-load.csv) | 339 | 0 | 1,391 | 7 | 38,403 | 39,005 | [Before](crewtest48-a-load-start.txt) · [After](crewtest48-a-load-end.txt) |
| [crewtest48-b-load](crewtest48-b-load.csv) | 353 | 731 | 3,227 | 13 | 102,099 | 99,459 | [Before](crewtest48-b-load-start.txt) · [After](crewtest48-b-load-end.txt) |
