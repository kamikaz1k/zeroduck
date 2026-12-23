# Other 14 queries · repeated within each query

These are single-query repetitions on shards 92–99. In each direction every reader sees the same number of warmups, positions, and previous engines. One DuckDB process per query serves all measured rounds in that direction. The [complete lists](distance48.md) measure a different access pattern.

Readers A, B and C in order are `direct-index-next`, `direct-lend`, `direct-pages`. These labels stay the same in reverse order. Sums use per-query medians in milliseconds. Ratios above 1 favor the denominator.

| Queries | Order | v47 | A | B | C | DuckDB | v47 / A | v47 / C | B / C | DuckDB / C |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All (14) | Forward | 554.05 | 562.42 | 550.75 | 542.87 | 965.13 | 0.985× | 1.021× | 1.015× | 1.778× |
| All (14) | Reverse | 537.73 | 542.54 | 516.55 | 523.16 | 917.22 | 0.991× | 1.028× | 0.987× | 1.753× |
| All (14) | Both | 545.12 | 554.11 | 531.01 | 529.18 | 945.56 | 0.984× | 1.030× | 1.003× | 1.787× |

## Within-round comparisons

The CPU column compares guest CPU time for B and C. A positive saving is a median reduction in time relative to B. Wins count all rounds where C was faster than B.

| Query | v47 / A | v47 / C | B / C forward | B / C reverse | B / C | CPU B / C | Saved ms | Wins | DuckDB / C |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Users by OS | 1.045× | 1.039× | 0.992× | 0.991× | 0.991× | 1.003× | -0.16 | 19/40 | 2.058× |
| Users by agent | 1.023× | 1.005× | 0.994× | 0.989× | 0.994× | 0.995× | -0.11 | 17/40 | 2.065× |
| Users by language | 1.072× | 1.070× | 1.162× | 0.988× | 1.037× | 1.027× | +0.90 | 26/40 | 2.430× |
| Users by campaign source | 0.989× | 1.015× | 1.015× | 0.988× | 0.990× | 0.984× | -0.08 | 19/40 | 1.438× |
| Top titles by users | 1.045× | 1.019× | 1.002× | 0.997× | 0.998× | 1.018× | -0.18 | 20/40 | 2.087× |
| Country and OS | 0.929× | 1.007× | 0.927× | 1.036× | 0.992× | 1.016× | -0.15 | 19/40 | 1.220× |
| Minor version and OS | 0.942× | 0.985× | 1.025× | 0.905× | 0.987× | 0.960× | -0.30 | 19/40 | 1.029× |
| Original URL and search engine | 0.988× | 0.990× | 0.962× | 1.021× | 0.986× | 0.996× | -1.26 | 18/40 | 1.107× |
| Distinct original URLs | 0.985× | 1.063× | 0.995× | 0.977× | 0.995× | 0.982× | -0.35 | 19/40 | 1.438× |
| Distinct titles | 0.975× | 1.049× | 1.011× | 1.018× | 1.015× | 0.992× | +1.17 | 26/40 | 1.623× |
| Distinct campaigns | 0.992× | 1.016× | 0.997× | 0.977× | 0.980× | 0.994× | -0.04 | 17/40 | 3.200× |
| Distinct client addresses | 1.012× | 1.010× | 0.993× | 1.034× | 1.013× | 1.005× | +0.15 | 22/40 | 2.789× |
| Referer contains www. | 1.001× | 1.008× | 1.006× | 0.981× | 0.994× | 1.003× | -0.18 | 18/40 | 3.144× |
| Original URL starts with https:// | 0.980× | 0.995× | 0.992× | 1.000× | 0.994× | 1.001× | -0.03 | 18/40 | 4.795× |

[Forward](manyfields48-a.csv) · [Reverse](manyfields48-b.csv) · [Drivers](manyfields48-repeats.sha256)

## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 40 measured rounds, 20 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 22 to 32 in A and 16 to 27 in B.

The 0 included queries from the expanded panel and the 14 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| direct-index-next | Other inputs | 0.998× | 1.94× | 0.984× | 1.71× | 4/14 |
| direct-lend | Other inputs | 1.014× | 1.96× | 1.027× | 1.78× | 8/14 |
| direct-pages | Other inputs | 1.019× | 1.97× | 1.030× | 1.79× | 9/14 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 5-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### direct-index-next

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| check-os | 1.071× | 1.025× | 1.045× | 1.028–1.066× | 1.03× | 2.06× | 0 / 0 |
| check-agent | 1.030× | 1.008× | 1.023× | 1.013–1.029× | 1.02× | 2.08× | 0 / 0 |
| check-language | 1.091× | 1.068× | 1.072× | 1.055–1.086× | 1.06× | 2.38× | 0 / 0 |
| check-source | 0.986× | 0.994× | 0.989× | 0.982–1.003× | 0.99× | 1.42× | 0 / 0 |
| check-visitors | 1.072× | 1.040× | 1.045× | 1.037–1.049× | 1.05× | 2.10× | 0 / 0 |
| check-country | 0.925× | 0.973× | 0.929× | 0.922–1.010× | 0.95× | 1.20× | 0 / 0 |
| check-minor | 0.904× | 1.029× | 0.942× | 0.911–0.972× | 0.98× | 1.02× | 0 / 0 |
| check-pages | 0.961× | 1.012× | 0.988× | 0.951–1.000× | 0.98× | 1.11× | 0 / 0 |
| check-original | 0.999× | 0.973× | 0.985× | 0.976–0.998× | 0.99× | 1.34× | 0 / 1 |
| check-titles | 0.966× | 0.985× | 0.975× | 0.964–0.981× | 0.97× | 1.45× | 0 / 0 |
| check-campaign | 1.008× | 0.981× | 0.992× | 0.991–1.025× | 1.00× | 3.24× | 0 / 0 |
| check-ip | 1.052× | 0.985× | 1.012× | 1.006–1.026× | 0.99× | 2.72× | 0 / 0 |
| check-referer | 0.999× | 1.003× | 1.001× | 0.999–1.002× | 1.01× | 3.20× | 0 / 0 |
| check-prefix | 0.977× | 0.992× | 0.980× | 0.976–0.992× | 1.00× | 4.78× | 0 / 0 |

### direct-lend

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| check-os | 1.035× | 1.013× | 1.028× | 1.016–1.053× | 1.03× | 2.09× | 0 / 0 |
| check-agent | 1.013× | 1.027× | 1.022× | 1.017–1.028× | 1.03× | 2.08× | 0 / 0 |
| check-language | 1.000× | 1.096× | 1.072× | 1.065–1.090× | 1.04× | 2.31× | 0 / 0 |
| check-source | 0.944× | 0.951× | 0.948× | 0.943–0.967× | 0.96× | 1.36× | 0 / 0 |
| check-visitors | 1.045× | 1.030× | 1.030× | 1.025–1.033× | 1.04× | 2.07× | 0 / 0 |
| check-country | 0.949× | 0.991× | 0.991× | 0.953–1.019× | 1.00× | 1.26× | 0 / 0 |
| check-minor | 0.986× | 1.135× | 1.010× | 1.007–1.050× | 1.04× | 1.04× | 0 / 0 |
| check-pages | 1.027× | 1.007× | 1.015× | 1.010–1.020× | 1.01× | 1.13× | 0 / 0 |
| check-original | 1.082× | 1.070× | 1.075× | 1.073–1.083× | 0.96× | 1.42× | 0 / 1 |
| check-titles | 1.021× | 1.067× | 1.048× | 1.025–1.051× | 0.97× | 1.57× | 0 / 0 |
| check-campaign | 0.967× | 1.024× | 0.977× | 0.967–0.984× | 1.01× | 3.30× | 0 / 0 |
| check-ip | 0.999× | 0.980× | 0.991× | 0.987–0.994× | 0.99× | 2.73× | 0 / 0 |
| check-referer | 1.031× | 1.001× | 1.005× | 1.003–1.005× | 1.01× | 3.11× | 0 / 0 |
| check-prefix | 1.000× | 0.981× | 0.988× | 0.981–0.991× | 0.99× | 4.78× | 0 / 0 |

### direct-pages

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| check-os | 1.048× | 1.026× | 1.039× | 1.030–1.049× | 1.04× | 2.06× | 0 / 0 |
| check-agent | 1.000× | 1.006× | 1.005× | 1.005–1.007× | 1.02× | 2.07× | 0 / 0 |
| check-language | 1.127× | 1.050× | 1.070× | 1.050–1.098× | 1.07× | 2.43× | 0 / 0 |
| check-source | 1.017× | 1.012× | 1.015× | 1.012–1.017× | 0.99× | 1.44× | 0 / 0 |
| check-visitors | 1.009× | 1.030× | 1.019× | 1.009–1.033× | 1.04× | 2.09× | 0 / 0 |
| check-country | 1.003× | 1.020× | 1.007× | 1.003–1.017× | 1.02× | 1.22× | 0 / 0 |
| check-minor | 1.010× | 0.969× | 0.985× | 0.973–0.996× | 0.99× | 1.03× | 0 / 0 |
| check-pages | 0.988× | 0.996× | 0.990× | 0.988–0.996× | 1.00× | 1.11× | 0 / 0 |
| check-original | 1.055× | 1.065× | 1.063× | 1.045–1.069× | 0.93× | 1.44× | 0 / 0 |
| check-titles | 1.049× | 1.047× | 1.049× | 1.038–1.051× | 0.98× | 1.62× | 0 / 0 |
| check-campaign | 1.019× | 1.007× | 1.016× | 0.983–1.035× | 1.02× | 3.20× | 0 / 0 |
| check-ip | 1.033× | 0.992× | 1.010× | 0.999–1.032× | 1.00× | 2.79× | 0 / 0 |
| check-referer | 1.039× | 0.993× | 1.008× | 1.004–1.014× | 1.01× | 3.14× | 0 / 0 |
| check-prefix | 1.002× | 0.989× | 0.995× | 0.993–1.002× | 1.00× | 4.79× | 0 / 0 |

[manyfields48-a](manyfields48-a.csv) · [manyfields48-b](manyfields48-b.csv)
## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [manyfields48-a-load](manyfields48-a-load.csv) | 488 | 827 | 2,417 | 16 | 47,688 | 47,477 | [Before](manyfields48-a-load-start.txt) · [After](manyfields48-a-load-end.txt) |
| [manyfields48-b-load](manyfields48-b-load.csv) | 266 | 0 | 1,758 | 16 | 33,918 | 32,150 | [Before](manyfields48-b-load-start.txt) · [After](manyfields48-b-load-end.txt) |
