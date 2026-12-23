# Standalone runs on the other 14 queries

One ZeroLang executable and DuckDB 2.0.1 share each study. Each query opens a new reader. DuckDB stays open for one direction. The order of the four studies is installed, trial, trial, installed. Each study starts with forward queries and then reverses them. The two readers therefore have separate DuckDB observations. Use the [matched comparison](transfer48.md) when attributing changes to code.

Each direction includes a complete warmup, followed by eight measured passes with the first engine alternating. Input paths on the last eight ClickBench shards, eight guest CPUs, query definitions and output checks match the other 14-query studies. Each query has the same weight in the geometric mean. Summed uses independent median times per query. A pass uses both actual totals in that round. A positive gap is time above half the DuckDB sum. The cut estimates how much faster a median pass needs to be with DuckDB fixed.

| Reader | Order | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× | Time cut |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| v47 | Study 1 | 2.215× | 1.998× | 672.0 | 1,342.9 | +0.5 | 1.884× | 7/16 | 5.8% |
| direct-index-next | Study 2 | 1.897× | 1.740× | 638.0 | 1,109.9 | +83.0 | 1.704× | 5/16 | 14.8% |
| direct-index-next | Study 3 | 1.969× | 1.695× | 823.5 | 1,396.1 | +125.5 | 1.845× | 8/16 | 7.8% |
| v47 | Study 4 | 1.900× | 1.517× | 847.8 | 1,286.0 | +204.8 | 1.522× | 3/16 | 23.9% |
| v47 | Forward | 2.089× | 1.976× | 721.8 | 1,426.5 | +8.6 | 1.876× | 5/16 | 6.2% |
| v47 | Reverse | 2.050× | 1.569× | 791.5 | 1,241.7 | +170.6 | 1.652× | 5/16 | 17.4% |
| v47 | Both | 2.040× | 1.736× | 757.5 | 1,315.3 | +99.9 | 1.759× | 10/32 | 12.1% |
| direct-index-next | Forward | 1.773× | 1.707× | 709.7 | 1,211.5 | +104.0 | 1.523× | 5/16 | 23.8% |
| direct-index-next | Reverse | 2.136× | 1.877× | 695.6 | 1,305.4 | +42.9 | 2.038× | 8/16 | 0.0% |
| direct-index-next | Both | 1.919× | 1.743× | 700.9 | 1,221.5 | +90.2 | 1.705× | 13/32 | 14.7% |

## Per-query gap to 2×

Summed query gaps add up to the overall gap for each reader before rounding. Every DuckDB time in this table belongs to the reader in that row.

| Query | Reader | Reader ms | DuckDB ms | Paired median | Gap ms | At 2× |
|---|---|---:|---:|---:|---:|---:|
| Distinct original URLs | v47 | 129.43 | 116.69 | 1.164× | +71.09 | 4/32 |
| Original URL and search engine | v47 | 137.05 | 140.77 | 1.022× | +66.67 | 3/32 |
| Distinct titles | v47 | 132.11 | 189.08 | 1.553× | +37.57 | 11/32 |
| Minor version and OS | v47 | 27.18 | 30.22 | 1.052× | +12.07 | 4/32 |
| Country and OS | v47 | 24.99 | 28.99 | 1.240× | +10.49 | 3/32 |
| Users by campaign source | v47 | 9.55 | 17.74 | 1.659× | +0.68 | 12/32 |
| Distinct campaigns | v47 | 2.49 | 10.50 | 3.858× | -2.76 | 29/32 |
| Users by OS | v47 | 22.82 | 51.70 | 2.204× | -3.03 | 21/32 |
| Users by agent | v47 | 21.48 | 54.93 | 2.179× | -5.98 | 20/32 |
| Distinct client addresses | v47 | 13.04 | 39.54 | 2.826× | -6.74 | 28/32 |
| Users by language | v47 | 24.47 | 66.74 | 2.428× | -8.90 | 23/32 |
| Original URL starts with https:// | v47 | 7.20 | 34.84 | 4.968× | -10.22 | 30/32 |
| Referer contains www. | v47 | 39.80 | 130.27 | 3.620× | -25.34 | 28/32 |
| Top titles by users | v47 | 165.91 | 403.28 | 2.363× | -35.73 | 22/32 |
| Original URL and search engine | direct-index-next | 132.13 | 146.45 | 1.058× | +58.91 | 4/32 |
| Distinct original URLs | direct-index-next | 97.83 | 113.34 | 1.231× | +41.15 | 5/32 |
| Distinct titles | direct-index-next | 111.15 | 162.61 | 1.486× | +29.84 | 9/32 |
| Minor version and OS | direct-index-next | 28.89 | 28.08 | 0.948× | +14.84 | 3/32 |
| Country and OS | direct-index-next | 25.40 | 29.67 | 1.090× | +10.56 | 4/32 |
| Users by campaign source | direct-index-next | 10.66 | 14.98 | 1.437× | +3.18 | 8/32 |
| Distinct campaigns | direct-index-next | 2.29 | 8.50 | 3.678× | -1.95 | 28/32 |
| Users by language | direct-index-next | 25.78 | 55.62 | 2.135× | -2.03 | 18/32 |
| Users by agent | direct-index-next | 22.15 | 48.45 | 2.131× | -2.08 | 18/32 |
| Distinct client addresses | direct-index-next | 14.38 | 33.97 | 2.790× | -2.60 | 24/32 |
| Users by OS | direct-index-next | 22.35 | 52.47 | 2.187× | -3.88 | 20/32 |
| Original URL starts with https:// | direct-index-next | 7.77 | 34.85 | 4.626× | -9.65 | 30/32 |
| Referer contains www. | direct-index-next | 41.64 | 115.44 | 2.992× | -16.07 | 25/32 |
| Top titles by users | direct-index-next | 158.47 | 377.05 | 2.258× | -30.05 | 19/32 |

## Effect of the preceding list

Each line is a median of complete pass totals. The first seat follows a list on the same engine. The second follows its competitor. The Linux guest cgroup includes unrelated work in its CPU and read counters.

| Study reader | Engine | Previous | Lists | Time ms | CPU ms | Reads MiB | Major faults |
|---|---|---|---:|---:|---:|---:|---:|
| v47 | v47 | Same | 16 | 859.2 | 5374.6 | 0.0 | 0.0 |
| v47 | v47 | Other | 16 | 862.4 | 5399.6 | 0.0 | 0.0 |
| v47 | DuckDB | Same | 16 | 1438.8 | 9618.7 | 0.0 | 0.0 |
| v47 | DuckDB | Other | 16 | 1483.5 | 9969.2 | 0.0 | 0.0 |
| direct-index-next | direct-index-next | Same | 16 | 753.4 | 4667.2 | 0.0 | 0.0 |
| direct-index-next | direct-index-next | Other | 16 | 769.5 | 4810.6 | 0.0 | 0.0 |
| direct-index-next | DuckDB | Same | 16 | 1272.7 | 8636.9 | 0.0 | 0.0 |
| direct-index-next | DuckDB | Other | 16 | 1419.6 | 9627.7 | 0.0 | 0.0 |

[Drivers](otherSolo48-drivers.sha256) · [Evidence](otherSolo48-evidence.sha256)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [otherSolo48-1-a-load](otherSolo48-1-a-load.csv) | 47 | 14 | 1,257 | 8 | 39,766 | 41,580 | [Before](otherSolo48-1-a-load-start.txt) · [After](otherSolo48-1-a-load-end.txt) |
| [otherSolo48-1-b-load](otherSolo48-1-b-load.csv) | 43 | 0 | 836 | 7 | 28,287 | 29,812 | [Before](otherSolo48-1-b-load-start.txt) · [After](otherSolo48-1-b-load-end.txt) |
| [otherSolo48-2-a-load](otherSolo48-2-a-load.csv) | 17 | 0 | 937 | 6 | 27,832 | 24,337 | [Before](otherSolo48-2-a-load-start.txt) · [After](otherSolo48-2-a-load-end.txt) |
| [otherSolo48-2-b-load](otherSolo48-2-b-load.csv) | 9 | 0 | 256 | 6 | 13,371 | 14,034 | [Before](otherSolo48-2-b-load-start.txt) · [After](otherSolo48-2-b-load-end.txt) |
| [otherSolo48-3-a-load](otherSolo48-3-a-load.csv) | 16 | 0 | 1,170 | 9 | 35,939 | 35,541 | [Before](otherSolo48-3-a-load-start.txt) · [After](otherSolo48-3-a-load-end.txt) |
| [otherSolo48-3-b-load](otherSolo48-3-b-load.csv) | 629 | 1,206 | 1,902 | 7 | 62,351 | 59,041 | [Before](otherSolo48-3-b-load-start.txt) · [After](otherSolo48-3-b-load-end.txt) |
| [otherSolo48-4-a-load](otherSolo48-4-a-load.csv) | 544 | 986 | 1,525 | 10 | 54,543 | 55,915 | [Before](otherSolo48-4-a-load-start.txt) · [After](otherSolo48-4-a-load-end.txt) |
| [otherSolo48-4-b-load](otherSolo48-4-b-load.csv) | 193 | 0 | 944 | 9 | 34,475 | 33,133 | [Before](otherSolo48-4-b-load-start.txt) · [After](otherSolo48-4-b-load-end.txt) |
