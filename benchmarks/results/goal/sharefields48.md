# Other 14 queries · repeated within each query

These are single-query repetitions on shards 92–99. In each direction every reader sees the same number of warmups, positions, and previous engines. One DuckDB process per query serves all measured rounds in that direction. The [complete lists](distance48.md) measure a different access pattern.

Readers A, B and C in order are `share-one`, `share-groups`, `share-soon`. These labels stay the same in reverse order. Sums use per-query medians in milliseconds. Ratios above 1 favor the denominator.

| Queries | Order | v47 | A | B | C | DuckDB | v47 / A | v47 / C | B / C | DuckDB / C |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All (14) | Forward | 549.11 | 535.36 | 550.60 | 558.92 | 976.53 | 1.026× | 0.982× | 0.985× | 1.747× |
| All (14) | Reverse | 577.19 | 574.01 | 576.63 | 553.06 | 1009.58 | 1.006× | 1.044× | 1.043× | 1.825× |
| All (14) | Both | 555.52 | 543.74 | 554.02 | 546.86 | 985.97 | 1.022× | 1.016× | 1.013× | 1.803× |

## Within-round comparisons

The CPU column compares guest CPU time for B and C. A positive saving is a median reduction in time relative to B. Wins count all rounds where C was faster than B.

| Query | v47 / A | v47 / C | B / C forward | B / C reverse | B / C | CPU B / C | Saved ms | Wins | DuckDB / C |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Users by OS | 0.952× | 0.972× | 0.986× | 1.006× | 1.006× | 0.988× | +0.09 | 21/40 | 1.983× |
| Users by agent | 1.011× | 0.989× | 1.006× | 0.981× | 0.992× | 1.004× | -0.14 | 19/40 | 2.008× |
| Users by language | 0.989× | 0.978× | 1.012× | 0.967× | 0.972× | 1.004× | -0.50 | 18/40 | 2.244× |
| Users by campaign source | 0.975× | 1.034× | 1.012× | 1.063× | 1.039× | 1.010× | +0.36 | 24/40 | 1.451× |
| Top titles by users | 1.024× | 1.026× | 0.964× | 0.978× | 0.971× | 0.982× | -3.48 | 15/40 | 2.097× |
| Country and OS | 0.965× | 0.920× | 1.020× | 1.032× | 1.032× | 1.013× | +0.54 | 21/40 | 1.294× |
| Minor version and OS | 1.000× | 0.975× | 1.047× | 1.000× | 1.030× | 0.990× | +0.58 | 21/40 | 0.983× |
| Original URL and search engine | 1.052× | 1.070× | 0.992× | 0.998× | 0.994× | 1.002× | -0.49 | 19/40 | 1.206× |
| Distinct original URLs | 0.983× | 1.023× | 0.991× | 1.021× | 1.004× | 1.020× | +0.27 | 21/40 | 1.276× |
| Distinct titles | 1.026× | 1.036× | 1.021× | 0.964× | 1.009× | 0.995× | +0.76 | 20/40 | 1.518× |
| Distinct campaigns | 0.969× | 0.996× | 1.067× | 1.098× | 1.076× | 1.030× | +0.22 | 29/40 | 3.418× |
| Distinct client addresses | 1.011× | 1.021× | 1.069× | 1.016× | 1.049× | 1.033× | +0.64 | 23/40 | 2.916× |
| Referer contains www. | 1.000× | 0.992× | 1.011× | 1.002× | 1.002× | 1.008× | +0.05 | 20/40 | 3.191× |
| Original URL starts with https:// | 0.996× | 1.004× | 1.041× | 0.957× | 0.975× | 0.999× | -0.13 | 18/40 | 4.503× |

[Forward](sharefields48-a.csv) · [Reverse](sharefields48-b.csv) · [Drivers](sharefields48-repeats.sha256)

## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 40 measured rounds, 20 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 11 to 15 in A and 12 to 16 in B.

The 0 included queries from the expanded panel and the 14 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| share-one | Other inputs | 0.996× | 1.94× | 1.022× | 1.81× | 2/14 |
| share-groups | Other inputs | 0.994× | 1.94× | 1.003× | 1.78× | 4/14 |
| share-soon | Other inputs | 1.002× | 1.95× | 1.016× | 1.80× | 5/14 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 5-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### share-one

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| check-os | 0.899× | 0.995× | 0.952× | 0.924–0.976× | 0.97× | 2.00× | 0 / 0 |
| check-agent | 0.992× | 1.012× | 1.011× | 0.987–1.012× | 1.01× | 2.00× | 0 / 0 |
| check-language | 0.998× | 0.982× | 0.989× | 0.988–0.991× | 1.01× | 2.23× | 0 / 0 |
| check-source | 0.984× | 0.972× | 0.975× | 0.971–0.988× | 0.98× | 1.37× | 0 / 0 |
| check-visitors | 1.041× | 1.024× | 1.024× | 1.019–1.033× | 1.00× | 2.21× | 0 / 0 |
| check-country | 0.940× | 1.021× | 0.965× | 0.956–1.003× | 1.00× | 1.24× | 0 / 0 |
| check-minor | 1.075× | 0.925× | 1.000× | 0.972–1.012× | 1.01× | 1.03× | 0 / 0 |
| check-pages | 1.052× | 1.074× | 1.052× | 1.037–1.070× | 1.01× | 1.21× | 0 / 0 |
| check-original | 1.018× | 0.926× | 0.983× | 0.970–1.004× | 0.99× | 1.24× | 0 / 0 |
| check-titles | 1.054× | 0.979× | 1.026× | 1.024–1.032× | 1.00× | 1.55× | 0 / 0 |
| check-campaign | 1.029× | 0.908× | 0.969× | 0.964–1.014× | 0.99× | 3.51× | 0 / 0 |
| check-ip | 1.011× | 0.999× | 1.011× | 1.008–1.017× | 1.00× | 2.83× | 0 / 0 |
| check-referer | 0.988× | 1.003× | 1.000× | 0.989–1.003× | 0.99× | 3.21× | 0 / 0 |
| check-prefix | 1.001× | 0.996× | 0.996× | 0.983–1.022× | 1.02× | 4.21× | 0 / 0 |

### share-groups

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| check-os | 0.949× | 0.989× | 0.976× | 0.959–0.989× | 0.98× | 2.02× | 0 / 0 |
| check-agent | 0.973× | 1.009× | 0.996× | 0.984–1.006× | 1.00× | 2.00× | 0 / 0 |
| check-language | 0.975× | 1.010× | 0.987× | 0.979–1.005× | 0.99× | 2.33× | 0 / 0 |
| check-source | 1.009× | 1.057× | 1.015× | 1.010–1.042× | 1.00× | 1.41× | 0 / 0 |
| check-visitors | 1.052× | 1.063× | 1.063× | 1.056–1.068× | 0.99× | 2.20× | 0 / 0 |
| check-country | 0.927× | 0.925× | 0.927× | 0.893–0.933× | 0.92× | 1.23× | 0 / 0 |
| check-minor | 1.057× | 0.978× | 1.008× | 0.979–1.054× | 1.00× | 1.00× | 0 / 0 |
| check-pages | 1.052× | 1.038× | 1.050× | 1.038–1.057× | 0.98× | 1.20× | 0 / 0 |
| check-original | 0.985× | 0.976× | 0.979× | 0.975–0.983× | 1.00× | 1.25× | 0 / 0 |
| check-titles | 0.984× | 0.995× | 0.988× | 0.975–1.009× | 1.00× | 1.54× | 0 / 0 |
| check-campaign | 0.935× | 0.884× | 0.929× | 0.907–0.935× | 0.95× | 3.28× | 0 / 0 |
| check-ip | 1.000× | 1.044× | 1.007× | 1.005–1.016× | 0.99× | 2.81× | 0 / 0 |
| check-referer | 0.980× | 0.996× | 0.996× | 0.993–0.998× | 0.99× | 3.16× | 0 / 0 |
| check-prefix | 0.916× | 1.013× | 1.007× | 0.975–1.013× | 1.02× | 4.40× | 0 / 0 |

### share-soon

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| check-os | 0.867× | 1.020× | 0.972× | 0.965–0.992× | 0.98× | 1.98× | 0 / 0 |
| check-agent | 0.993× | 0.972× | 0.989× | 0.978–0.991× | 1.00× | 2.01× | 0 / 0 |
| check-language | 0.971× | 0.987× | 0.978× | 0.969–0.994× | 1.00× | 2.24× | 0 / 0 |
| check-source | 1.007× | 1.075× | 1.034× | 1.006–1.069× | 1.01× | 1.45× | 0 / 0 |
| check-visitors | 1.012× | 1.041× | 1.026× | 1.019–1.040× | 0.99× | 2.10× | 0 / 0 |
| check-country | 0.912× | 0.981× | 0.920× | 0.885–0.927× | 0.93× | 1.29× | 0 / 0 |
| check-minor | 0.969× | 0.984× | 0.975× | 0.966–0.977× | 0.94× | 0.98× | 0 / 0 |
| check-pages | 1.060× | 1.095× | 1.070× | 1.057–1.072× | 0.99× | 1.21× | 0 / 0 |
| check-original | 1.016× | 1.058× | 1.023× | 1.017–1.034× | 1.03× | 1.28× | 0 / 0 |
| check-titles | 1.050× | 1.004× | 1.036× | 1.032–1.044× | 1.03× | 1.52× | 0 / 0 |
| check-campaign | 1.033× | 0.905× | 0.996× | 0.965–1.021× | 1.01× | 3.42× | 0 / 0 |
| check-ip | 1.038× | 0.960× | 1.021× | 1.002–1.044× | 1.01× | 2.92× | 0 / 0 |
| check-referer | 0.992× | 0.983× | 0.992× | 0.982–1.000× | 1.00× | 3.19× | 0 / 0 |
| check-prefix | 1.056× | 0.957× | 1.004× | 0.994–1.026× | 1.02× | 4.50× | 0 / 0 |

[sharefields48-a](sharefields48-a.csv) · [sharefields48-b](sharefields48-b.csv)
## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [sharefields48-a-load](sharefields48-a-load.csv) | 89 | 0 | 3,097 | 20 | 63,130 | 61,986 | [Before](sharefields48-a-load-start.txt) · [After](sharefields48-a-load-end.txt) |
| [sharefields48-b-load](sharefields48-b-load.csv) | 71 | 0 | 2,719 | 20 | 75,253 | 74,721 | [Before](sharefields48-b-load-start.txt) · [After](sharefields48-b-load-end.txt) |
