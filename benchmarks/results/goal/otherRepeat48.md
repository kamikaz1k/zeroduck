# Standalone runs on the other 14 queries

One ZeroLang executable and DuckDB 2.0.1 share each study. Each query opens a new reader. DuckDB stays open for one direction. The order of the four studies is installed, trial, trial, installed. Each study starts with forward queries and then reverses them. The two readers therefore have separate DuckDB observations. Use the [matched comparison](transfer48.md) when attributing changes to code.

Each direction includes a complete warmup, followed by eight measured passes with the first engine alternating. Input paths on the last eight ClickBench shards, eight guest CPUs, query definitions and output checks match the other 14-query studies. Each query has the same weight in the geometric mean. Summed uses independent median times per query. A pass uses both actual totals in that round. A positive gap is time above half the DuckDB sum. The cut estimates how much faster a median pass needs to be with DuckDB fixed.

| Reader | Order | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× | Time cut |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| v47 | Study 1 | 1.745× | 1.458× | 719.5 | 1,049.1 | +194.9 | 1.540× | 4/16 | 23.0% |
| direct-index-next | Study 2 | 1.702× | 1.455× | 967.9 | 1,408.5 | +263.6 | 1.458× | 2/16 | 27.1% |
| direct-index-next | Study 3 | 1.985× | 1.679× | 732.8 | 1,230.3 | +117.7 | 1.612× | 3/16 | 19.4% |
| v47 | Study 4 | 1.906× | 1.672× | 695.3 | 1,162.4 | +114.1 | 1.770× | 4/16 | 11.5% |
| v47 | Forward | 1.788× | 1.607× | 673.1 | 1,081.4 | +132.4 | 1.686× | 4/16 | 15.7% |
| v47 | Reverse | 1.914× | 1.606× | 725.4 | 1,165.0 | +142.8 | 1.678× | 4/16 | 16.1% |
| v47 | Both | 1.873× | 1.586× | 710.4 | 1,126.8 | +147.0 | 1.686× | 8/32 | 15.7% |
| direct-index-next | Forward | 1.743× | 1.575× | 862.3 | 1,358.2 | +183.2 | 1.473× | 4/16 | 26.3% |
| direct-index-next | Reverse | 1.901× | 1.651× | 786.2 | 1,297.7 | +137.3 | 1.582× | 1/16 | 20.9% |
| direct-index-next | Both | 1.862× | 1.643× | 804.0 | 1,321.3 | +143.4 | 1.561× | 5/32 | 22.0% |

## Per-query gap to 2×

Summed query gaps add up to the overall gap for each reader before rounding. Every DuckDB time in this table belongs to the reader in that row.

| Query | Reader | Reader ms | DuckDB ms | Paired median | Gap ms | At 2× |
|---|---|---:|---:|---:|---:|---:|
| Original URL and search engine | v47 | 131.16 | 113.54 | 0.887× | +74.39 | 3/32 |
| Distinct original URLs | v47 | 99.41 | 114.10 | 1.138× | +42.36 | 0/32 |
| Distinct titles | v47 | 113.33 | 151.78 | 1.452× | +37.44 | 2/32 |
| Minor version and OS | v47 | 28.14 | 26.66 | 0.966× | +14.81 | 1/32 |
| Country and OS | v47 | 24.92 | 28.16 | 1.195× | +10.84 | 0/32 |
| Users by campaign source | v47 | 9.69 | 14.61 | 1.596× | +2.38 | 4/32 |
| Users by agent | v47 | 22.59 | 44.31 | 2.146× | +0.44 | 18/32 |
| Top titles by users | v47 | 173.68 | 346.54 | 2.105× | +0.41 | 18/32 |
| Distinct campaigns | v47 | 2.73 | 7.77 | 3.106× | -1.16 | 29/32 |
| Users by OS | v47 | 22.40 | 48.28 | 2.053× | -1.74 | 18/32 |
| Distinct client addresses | v47 | 12.74 | 33.90 | 2.723× | -4.21 | 22/32 |
| Users by language | v47 | 23.21 | 57.02 | 2.189× | -5.29 | 19/32 |
| Original URL starts with https:// | v47 | 7.50 | 29.59 | 4.518× | -7.30 | 29/32 |
| Referer contains www. | v47 | 38.92 | 110.56 | 3.120× | -16.36 | 25/32 |
| Original URL and search engine | direct-index-next | 150.31 | 138.53 | 0.980× | +81.04 | 1/32 |
| Distinct original URLs | direct-index-next | 120.68 | 137.45 | 1.244× | +51.95 | 3/32 |
| Distinct titles | direct-index-next | 135.66 | 181.61 | 1.586× | +44.86 | 3/32 |
| Minor version and OS | direct-index-next | 31.81 | 30.70 | 0.980× | +16.46 | 2/32 |
| Country and OS | direct-index-next | 24.51 | 30.51 | 1.305× | +9.26 | 2/32 |
| Users by OS | direct-index-next | 29.21 | 51.08 | 1.794× | +3.67 | 14/32 |
| Users by campaign source | direct-index-next | 11.66 | 18.13 | 1.602× | +2.60 | 9/32 |
| Users by agent | direct-index-next | 27.41 | 52.15 | 1.633× | +1.34 | 12/32 |
| Distinct campaigns | direct-index-next | 2.55 | 9.36 | 3.437× | -2.13 | 29/32 |
| Users by language | direct-index-next | 27.15 | 61.06 | 2.335× | -3.38 | 22/32 |
| Distinct client addresses | direct-index-next | 14.71 | 39.73 | 2.718× | -5.16 | 24/32 |
| Original URL starts with https:// | direct-index-next | 8.17 | 36.40 | 3.951× | -10.03 | 31/32 |
| Referer contains www. | direct-index-next | 50.09 | 129.11 | 2.888× | -14.46 | 23/32 |
| Top titles by users | direct-index-next | 170.09 | 405.43 | 2.086× | -32.63 | 19/32 |

## Effect of the preceding list

Each line is a median of complete pass totals. The first seat follows a list on the same engine. The second follows its competitor. The Linux guest cgroup includes unrelated work in its CPU and read counters.

| Study reader | Engine | Previous | Lists | Time ms | CPU ms | Reads MiB | Major faults |
|---|---|---|---:|---:|---:|---:|---:|
| v47 | v47 | Same | 16 | 757.7 | 4743.4 | 0.0 | 0.0 |
| v47 | v47 | Other | 16 | 718.3 | 4467.5 | 0.0 | 0.0 |
| v47 | DuckDB | Same | 16 | 1261.2 | 8273.2 | 0.0 | 0.0 |
| v47 | DuckDB | Other | 16 | 1200.4 | 8066.2 | 0.0 | 0.0 |
| direct-index-next | direct-index-next | Same | 16 | 968.1 | 6141.4 | 0.0 | 0.0 |
| direct-index-next | direct-index-next | Other | 16 | 928.1 | 6022.0 | 0.0 | 0.0 |
| direct-index-next | DuckDB | Same | 16 | 1469.5 | 9665.8 | 0.0 | 0.0 |
| direct-index-next | DuckDB | Other | 16 | 1357.1 | 9015.8 | 0.0 | 0.0 |

[Drivers](otherRepeat48-drivers.sha256) · [Evidence](otherRepeat48-evidence.sha256)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [otherRepeat48-1-a-load](otherRepeat48-1-a-load.csv) | 627 | 0 | 737 | 4 | 15,324 | 17,681 | [Before](otherRepeat48-1-a-load-start.txt) · [After](otherRepeat48-1-a-load-end.txt) |
| [otherRepeat48-1-b-load](otherRepeat48-1-b-load.csv) | 43 | 0 | 1,204 | 7 | 34,972 | 32,807 | [Before](otherRepeat48-1-b-load-start.txt) · [After](otherRepeat48-1-b-load-end.txt) |
| [otherRepeat48-2-a-load](otherRepeat48-2-a-load.csv) | 423 | 2,656 | 3,652 | 17 | 80,370 | 73,475 | [Before](otherRepeat48-2-a-load-start.txt) · [After](otherRepeat48-2-a-load-end.txt) |
| [otherRepeat48-2-b-load](otherRepeat48-2-b-load.csv) | 124 | 0 | 1,031 | 11 | 33,263 | 34,288 | [Before](otherRepeat48-2-b-load-start.txt) · [After](otherRepeat48-2-b-load-end.txt) |
| [otherRepeat48-3-a-load](otherRepeat48-3-a-load.csv) | 48 | 0 | 718 | 6 | 21,369 | 18,457 | [Before](otherRepeat48-3-a-load-start.txt) · [After](otherRepeat48-3-a-load-end.txt) |
| [otherRepeat48-3-b-load](otherRepeat48-3-b-load.csv) | 39 | 0 | 416 | 10 | 13,952 | 12,349 | [Before](otherRepeat48-3-b-load-start.txt) · [After](otherRepeat48-3-b-load-end.txt) |
| [otherRepeat48-4-a-load](otherRepeat48-4-a-load.csv) | 59 | 0 | 572 | 6 | 20,654 | 19,755 | [Before](otherRepeat48-4-a-load-start.txt) · [After](otherRepeat48-4-a-load-end.txt) |
| [otherRepeat48-4-b-load](otherRepeat48-4-b-load.csv) | 63 | 0 | 542 | 6 | 18,192 | 19,141 | [Before](otherRepeat48-4-b-load-start.txt) · [After](otherRepeat48-4-b-load-end.txt) |
