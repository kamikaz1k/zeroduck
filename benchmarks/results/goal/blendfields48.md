# Other 14 queries · repeated within each query

These are single-query repetitions on shards 92–99. In each direction every reader sees the same number of warmups, positions, and previous engines. One DuckDB process per query serves all measured rounds in that direction. The [complete lists](distance48.md) measure a different access pattern.

Readers A, B and C in order are `direct-index-next`, `lend-fixed`, `direct-lend`. These labels stay the same in reverse order. Sums use per-query medians in milliseconds. Ratios above 1 favor the denominator.

| Queries | Order | v47 | A | B | C | DuckDB | v47 / A | v47 / C | B / C | DuckDB / C |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All (14) | Forward | 567.68 | 559.79 | 568.56 | 564.77 | 948.83 | 1.014× | 1.005× | 1.007× | 1.680× |
| All (14) | Reverse | 691.51 | 673.57 | 665.28 | 667.33 | 1166.10 | 1.027× | 1.036× | 0.997× | 1.747× |
| All (14) | Both | 611.55 | 598.17 | 600.35 | 606.95 | 1060.40 | 1.022× | 1.008× | 0.989× | 1.747× |

## Within-round comparisons

The CPU column compares guest CPU time for B and C. A positive saving is a median reduction in time relative to B. Wins count all rounds where C was faster than B.

| Query | v47 / A | v47 / C | B / C forward | B / C reverse | B / C | CPU B / C | Saved ms | Wins | DuckDB / C |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Users by OS | 1.034× | 1.023× | 1.034× | 1.035× | 1.035× | 1.034× | +0.68 | 27/40 | 2.062× |
| Users by agent | 1.053× | 1.009× | 0.998× | 1.103× | 1.010× | 1.011× | +0.17 | 22/40 | 2.061× |
| Users by language | 1.059× | 1.031× | 1.096× | 1.040× | 1.082× | 1.063× | +1.57 | 25/40 | 2.512× |
| Users by campaign source | 0.992× | 0.990× | 0.971× | 0.989× | 0.973× | 0.964× | -0.25 | 18/40 | 1.338× |
| Top titles by users | 1.154× | 1.094× | 1.069× | 0.974× | 1.043× | 1.053× | +5.32 | 23/40 | 2.125× |
| Country and OS | 0.975× | 0.897× | 0.902× | 0.911× | 0.906× | 0.902× | -2.04 | 15/40 | 1.117× |
| Minor version and OS | 0.901× | 0.922× | 1.055× | 1.032× | 1.055× | 1.070× | +1.42 | 23/40 | 0.943× |
| Original URL and search engine | 1.008× | 0.994× | 0.963× | 1.103× | 1.000× | 1.005× | +0.04 | 20/40 | 1.142× |
| Distinct original URLs | 1.013× | 1.067× | 0.920× | 1.004× | 0.963× | 0.977× | -2.70 | 17/40 | 1.315× |
| Distinct titles | 0.975× | 1.053× | 1.007× | 0.980× | 0.996× | 0.973× | -0.38 | 20/40 | 1.564× |
| Distinct campaigns | 1.007× | 0.988× | 1.054× | 0.956× | 1.011× | 1.005× | +0.02 | 21/40 | 3.278× |
| Distinct client addresses | 0.976× | 1.006× | 1.017× | 1.020× | 1.017× | 0.999× | +0.19 | 23/40 | 2.761× |
| Referer contains www. | 1.009× | 0.981× | 1.001× | 0.980× | 0.995× | 0.999× | -0.14 | 19/40 | 3.032× |
| Original URL starts with https:// | 0.997× | 0.993× | 0.976× | 0.905× | 0.945× | 0.983× | -0.30 | 15/40 | 4.653× |

[Forward](blendfields48-a.csv) · [Reverse](blendfields48-b.csv) · [Drivers](blendfields48-repeats.sha256)

## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 40 measured rounds, 20 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 13 to 16 in A and 13 to 124 in B.

The 0 included queries from the expanded panel and the 14 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| direct-index-next | Other inputs | 1.010× | 1.94× | 1.022× | 1.77× | 5/14 |
| lend-fixed | Other inputs | 1.000× | 1.93× | 1.019× | 1.77× | 3/14 |
| direct-lend | Other inputs | 1.002× | 1.92× | 1.008× | 1.75× | 4/14 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 5-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### direct-index-next

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| check-os | 0.991× | 1.057× | 1.034× | 0.993–1.047× | 1.02× | 2.05× | 0 / 0 |
| check-agent | 0.996× | 1.122× | 1.053× | 1.030–1.067× | 1.02× | 2.07× | 0 / 0 |
| check-language | 1.077× | 1.037× | 1.059× | 1.046–1.068× | 1.03× | 2.45× | 0 / 0 |
| check-source | 0.992× | 0.987× | 0.992× | 0.942–1.010× | 0.97× | 1.38× | 0 / 0 |
| check-visitors | 1.149× | 1.159× | 1.154× | 1.148–1.158× | 1.07× | 2.25× | 0 / 0 |
| check-country | 0.965× | 1.056× | 0.975× | 0.934–1.021× | 0.95× | 1.23× | 0 / 0 |
| check-minor | 0.979× | 0.882× | 0.901× | 0.897–0.930× | 0.87× | 0.97× | 0 / 0 |
| check-pages | 0.985× | 1.031× | 1.008× | 0.985–1.017× | 1.02× | 1.13× | 0 / 0 |
| check-original | 1.006× | 1.017× | 1.013× | 1.001–1.017× | 1.01× | 1.31× | 0 / 0 |
| check-titles | 0.960× | 1.016× | 0.975× | 0.970–1.009× | 0.99× | 1.47× | 0 / 0 |
| check-campaign | 1.007× | 1.007× | 1.007× | 0.996–1.014× | 1.00× | 3.28× | 0 / 0 |
| check-ip | 0.967× | 0.995× | 0.976× | 0.963–1.002× | 0.99× | 2.70× | 0 / 0 |
| check-referer | 1.007× | 1.019× | 1.009× | 1.005–1.016× | 1.02× | 3.10× | 0 / 0 |
| check-prefix | 0.997× | 1.004× | 0.997× | 0.992–1.006× | 0.98× | 4.74× | 0 / 0 |

### lend-fixed

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| check-os | 0.964× | 1.030× | 0.995× | 0.973–1.006× | 0.99× | 1.98× | 0 / 0 |
| check-agent | 0.989× | 1.011× | 0.999× | 0.994–1.004× | 1.00× | 2.00× | 0 / 0 |
| check-language | 0.951× | 0.965× | 0.954× | 0.950–0.957× | 0.98× | 2.23× | 0 / 0 |
| check-source | 0.975× | 0.984× | 0.975× | 0.959–1.008× | 0.98× | 1.37× | 0 / 0 |
| check-visitors | 0.995× | 1.044× | 1.017× | 1.000–1.021× | 1.00× | 2.13× | 0 / 0 |
| check-country | 1.030× | 1.000× | 1.024× | 0.999–1.036× | 1.03× | 1.29× | 0 / 0 |
| check-minor | 0.904× | 0.935× | 0.912× | 0.909–0.942× | 0.93× | 0.95× | 0 / 0 |
| check-pages | 1.048× | 0.944× | 1.027× | 0.967–1.042× | 1.02× | 1.16× | 0 / 0 |
| check-original | 1.047× | 1.073× | 1.062× | 1.036–1.086× | 0.96× | 1.31× | 0 / 0 |
| check-titles | 1.023× | 1.080× | 1.057× | 1.037–1.066× | 0.97× | 1.53× | 0 / 0 |
| check-campaign | 1.016× | 1.036× | 1.025× | 1.018–1.034× | 0.99× | 3.23× | 0 / 0 |
| check-ip | 0.969× | 0.958× | 0.964× | 0.955–0.968× | 0.95× | 2.70× | 0 / 0 |
| check-referer | 0.997× | 1.007× | 1.001× | 0.993–1.005× | 1.02× | 3.09× | 0 / 0 |
| check-prefix | 1.008× | 0.969× | 1.002× | 0.998–1.003× | 1.00× | 4.86× | 0 / 0 |

### direct-lend

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| check-os | 0.995× | 1.083× | 1.023× | 1.018–1.034× | 1.02× | 2.06× | 0 / 0 |
| check-agent | 0.994× | 1.082× | 1.009× | 1.004–1.036× | 1.00× | 2.06× | 0 / 0 |
| check-language | 1.052× | 1.020× | 1.031× | 1.026–1.055× | 1.03× | 2.51× | 0 / 0 |
| check-source | 0.963× | 1.001× | 0.990× | 0.948–1.001× | 1.00× | 1.34× | 0 / 0 |
| check-visitors | 1.063× | 1.119× | 1.094× | 1.049–1.111× | 1.07× | 2.12× | 0 / 0 |
| check-country | 0.924× | 0.873× | 0.897× | 0.890–0.906× | 0.90× | 1.12× | 0 / 0 |
| check-minor | 0.952× | 0.877× | 0.922× | 0.918–0.952× | 0.94× | 0.94× | 0 / 0 |
| check-pages | 0.994× | 0.949× | 0.994× | 0.990–1.025× | 0.99× | 1.14× | 0 / 0 |
| check-original | 1.025× | 1.074× | 1.067× | 1.064–1.068× | 0.97× | 1.32× | 0 / 0 |
| check-titles | 1.040× | 1.075× | 1.053× | 1.039–1.078× | 0.96× | 1.56× | 0 / 0 |
| check-campaign | 1.005× | 0.982× | 0.988× | 0.985–0.997× | 1.00× | 3.28× | 0 / 0 |
| check-ip | 0.995× | 1.009× | 1.006× | 1.003–1.007× | 1.01× | 2.76× | 0 / 0 |
| check-referer | 0.994× | 0.959× | 0.981× | 0.975–0.993× | 0.99× | 3.03× | 0 / 0 |
| check-prefix | 1.009× | 0.920× | 0.993× | 0.985–1.021× | 0.98× | 4.65× | 0 / 0 |

[blendfields48-a](blendfields48-a.csv) · [blendfields48-b](blendfields48-b.csv)
## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [blendfields48-a-load](blendfields48-a-load.csv) | 79 | 0 | 3,180 | 21 | 71,054 | 69,176 | [Before](blendfields48-a-load-start.txt) · [After](blendfields48-a-load-end.txt) |
| [blendfields48-b-load](blendfields48-b-load.csv) | 4,121 | 4,546 | 5,774 | 42 | 196,609 | 190,774 | [Before](blendfields48-b-load-start.txt) · [After](blendfields48-b-load-end.txt) |
