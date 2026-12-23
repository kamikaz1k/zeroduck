# Two standalone series on the other 14 queries

Each reader runs on its own against DuckDB. The first and last studies in each series use v47. The two middle studies use the trial with direct offsets, compact reduction and prefetch. The second series began when the one-minute load had fallen. Every pass remains in its original series even when load changes. The host load includes unrelated activity and the VM. No causal effect can be inferred from these timing differences.

| Series | Study | Reader | Direction | Host load range | Swap out MiB | ZeroLang cores | DuckDB cores | ZeroLang reads MiB | DuckDB reads MiB | Summed | Median pass | At 2× |
|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| [otherSolo48](otherSolo48.md) | 1 | v47 | [Forward](otherSolo48-1-a.csv) | [39.0–72.7](otherSolo48-1-a-load.csv) | 14 | 6.19 | 6.75 | 0.0 | 0.0 | 2.298× | 2.042× | 4/8 |
| [otherSolo48](otherSolo48.md) | 1 | v47 | [Reverse](otherSolo48-1-b.csv) | [72.7–107.1](otherSolo48-1-b-load.csv) | 0 | 6.12 | 6.64 | 0.0 | 0.0 | 1.745× | 1.652× | 3/8 |
| [otherSolo48](otherSolo48.md) | 2 | direct-index-next | [Forward](otherSolo48-2-a.csv) | [89.8–110.7](otherSolo48-2-a-load.csv) | 0 | 6.19 | 6.72 | 0.0 | 0.0 | 1.801× | 1.715× | 3/8 |
| [otherSolo48](otherSolo48.md) | 2 | direct-index-next | [Reverse](otherSolo48-2-b.csv) | [74.7–89.8](otherSolo48-2-b-load.csv) | 0 | 6.22 | 6.71 | 0.0 | 0.0 | 1.711× | 1.693× | 2/8 |
| [otherSolo48](otherSolo48.md) | 3 | direct-index-next | [Forward](otherSolo48-3-a.csv) | [71.2–82.4](otherSolo48-3-a-load.csv) | 0 | 6.32 | 6.64 | 0.0 | 0.0 | 1.436× | 1.429× | 2/8 |
| [otherSolo48](otherSolo48.md) | 3 | direct-index-next | [Reverse](otherSolo48-3-b.csv) | [72.3–117.1](otherSolo48-3-b-load.csv) | 1,206 | 6.35 | 6.68 | 0.0 | 0.0 | 2.375× | 3.216× | 6/8 |
| [otherSolo48](otherSolo48.md) | 4 | v47 | [Forward](otherSolo48-4-a.csv) | [117.1–171.0](otherSolo48-4-a-load.csv) | 986 | 6.61 | 6.75 | 0.0 | 0.0 | 1.570× | 1.523× | 1/8 |
| [otherSolo48](otherSolo48.md) | 4 | v47 | [Reverse](otherSolo48-4-b.csv) | [171.0–214.2](otherSolo48-4-b-load.csv) | 0 | 6.33 | 6.66 | 0.0 | 0.0 | 1.508× | 1.488× | 2/8 |
| [otherRepeat48](otherRepeat48.md) | 1 | v47 | [Forward](otherRepeat48-1-a.csv) | [24.9–28.3](otherRepeat48-1-a-load.csv) | 0 | 6.20 | 6.60 | 0.0 | 0.0 | 1.455× | 1.449× | 1/8 |
| [otherRepeat48](otherRepeat48.md) | 1 | v47 | [Reverse](otherRepeat48-1-b.csv) | [26.5–49.3](otherRepeat48-1-b-load.csv) | 0 | 6.23 | 6.61 | 0.0 | 0.0 | 1.755× | 1.655× | 3/8 |
| [otherRepeat48](otherRepeat48.md) | 2 | direct-index-next | [Forward](otherRepeat48-2-a.csv) | [42.7–239.5](otherRepeat48-2-a-load.csv) | 2,656 | 6.52 | 6.62 | 0.0 | 0.0 | 1.180× | 1.191× | 1/8 |
| [otherRepeat48](otherRepeat48.md) | 2 | direct-index-next | [Reverse](otherRepeat48-2-b.csv) | [239.5–325.6](otherRepeat48-2-b-load.csv) | 0 | 6.45 | 6.71 | 0.0 | 0.0 | 1.631× | 1.561× | 1/8 |
| [otherRepeat48](otherRepeat48.md) | 3 | direct-index-next | [Forward](otherRepeat48-3-a.csv) | [325.6–349.9](otherRepeat48-3-a-load.csv) | 0 | 6.40 | 6.65 | 0.0 | 0.0 | 1.678× | 1.701× | 3/8 |
| [otherRepeat48](otherRepeat48.md) | 3 | direct-index-next | [Reverse](otherRepeat48-3-b.csv) | [335.1–349.9](otherRepeat48-3-b-load.csv) | 0 | 6.36 | 6.59 | 0.0 | 0.0 | 1.683× | 1.612× | 0/8 |
| [otherRepeat48](otherRepeat48.md) | 4 | v47 | [Forward](otherRepeat48-4-a.csv) | [318.3–335.1](otherRepeat48-4-a-load.csv) | 0 | 6.28 | 6.68 | 0.0 | 0.0 | 1.748× | 1.823× | 3/8 |
| [otherRepeat48](otherRepeat48.md) | 4 | v47 | [Reverse](otherRepeat48-4-b.csv) | [280.2–318.3](otherRepeat48-4-b-load.csv) | 0 | 6.18 | 6.70 | 0.0 | 0.0 | 1.681× | 1.678× | 1/8 |

Cores are guest CPU time divided by elapsed time, median over the eight passes in that direction. Guest reads use the same unit of observation. The VM cgroup covers all work, including the CLI. Host load is a series of sampled one-minute averages across ten host CPUs. The swap column comes from macOS before and after the entire direction.

## Paired observations by reader

| Reader | Series | Geometric | Summed | ZeroLang ms | DuckDB ms | Gap ms | Median pass | At 2× | Median cut |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| v47 | otherSolo48 | 2.040× | 1.736× | 757.5 | 1,315.3 | +99.9 | 1.759× | 10/32 | 12.1% |
| v47 | otherRepeat48 | 1.873× | 1.586× | 710.4 | 1,126.8 | +147.0 | 1.686× | 8/32 | 15.7% |
| v47 | Pooled | 1.945× | 1.661× | 717.9 | 1,192.8 | +121.5 | 1.716× | 18/64 | 14.2% |
| direct-index-next | otherSolo48 | 1.919× | 1.743× | 700.9 | 1,221.5 | +90.2 | 1.705× | 13/32 | 14.7% |
| direct-index-next | otherRepeat48 | 1.862× | 1.643× | 804.0 | 1,321.3 | +143.4 | 1.561× | 5/32 | 22.0% |
| direct-index-next | Pooled | 1.895× | 1.682× | 762.7 | 1,283.1 | +121.1 | 1.604× | 18/64 | 19.8% |

## Contributions to the summed gap

A positive gap shows how many milliseconds the query exceeds half its own DuckDB median. The last column counts all eight separate directions where that gap was positive. A rank based on consistent misses helps avoid optimizing a single busy interval.

| Reader | Query | First ms | Second ms | Pooled ms | Orders above budget |
|---|---|---:|---:|---:|---:|
| v47 | Original URL and search engine | +66.67 | +74.39 | +73.63 | 8/8 |
| v47 | Distinct original URLs | +71.09 | +42.36 | +47.13 | 8/8 |
| v47 | Minor version and OS | +12.07 | +14.81 | +14.19 | 8/8 |
| v47 | Country and OS | +10.49 | +10.84 | +10.49 | 8/8 |
| v47 | Distinct titles | +37.57 | +37.44 | +36.78 | 7/8 |
| v47 | Users by campaign source | +0.68 | +2.38 | +1.98 | 7/8 |
| v47 | Users by agent | -5.98 | +0.44 | -1.90 | 3/8 |
| v47 | Users by OS | -3.03 | -1.74 | -2.15 | 3/8 |
| v47 | Distinct client addresses | -6.74 | -4.21 | -5.45 | 1/8 |
| v47 | Distinct campaigns | -2.76 | -1.16 | -1.82 | 0/8 |
| v47 | Users by language | -8.90 | -5.29 | -6.55 | 0/8 |
| v47 | Original URL starts with https:// | -10.22 | -7.30 | -9.13 | 0/8 |
| v47 | Top titles by users | -35.73 | +0.41 | -14.35 | 0/8 |
| v47 | Referer contains www. | -25.34 | -16.36 | -21.29 | 0/8 |
| direct-index-next | Original URL and search engine | +58.91 | +81.04 | +71.23 | 8/8 |
| direct-index-next | Minor version and OS | +14.84 | +16.46 | +15.19 | 8/8 |
| direct-index-next | Country and OS | +10.56 | +9.26 | +10.23 | 8/8 |
| direct-index-next | Users by campaign source | +3.18 | +2.60 | +2.66 | 8/8 |
| direct-index-next | Distinct original URLs | +41.15 | +51.95 | +45.23 | 7/8 |
| direct-index-next | Distinct titles | +29.84 | +44.86 | +44.33 | 7/8 |
| direct-index-next | Users by OS | -3.88 | +3.67 | -2.04 | 5/8 |
| direct-index-next | Users by agent | -2.08 | +1.34 | +0.49 | 4/8 |
| direct-index-next | Users by language | -2.03 | -3.38 | -3.11 | 2/8 |
| direct-index-next | Top titles by users | -30.05 | -32.63 | -29.69 | 2/8 |
| direct-index-next | Distinct client addresses | -2.60 | -5.16 | -4.34 | 1/8 |
| direct-index-next | Referer contains www. | -16.07 | -14.46 | -17.27 | 1/8 |
| direct-index-next | Distinct campaigns | -1.95 | -2.13 | -2.01 | 0/8 |
| direct-index-next | Original URL starts with https:// | -9.65 | -10.03 | -9.80 | 0/8 |
