# Other 14 queries · repeated within each query

These are single-query repetitions on shards 92–99. In each direction every reader sees the same number of warmups, positions, and previous engines. One DuckDB process per query serves all measured rounds in that direction. The [complete lists](distance48.md) measure a different access pattern.

A has the same bytes as v47. B and C differ at a single instruction. B calculates the address and C also issues the prefetch. The Prefetch subset contains all four queries reaching the hint in both [untimed checks](paths48.md).

Readers A, B and C in order are `control-copy`, `direct-index-quiet`, `direct-index-next`. These labels stay the same in reverse order. Sums use per-query medians in milliseconds. Ratios above 1 favor the denominator.

| Queries | Order | v47 | A | B | C | DuckDB | v47 / A | v47 / C | B / C | DuckDB / C |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All (14) | Forward | 595.53 | 597.67 | 584.76 | 589.93 | 1006.26 | 0.996× | 1.009× | 0.991× | 1.706× |
| All (14) | Reverse | 611.17 | 611.65 | 592.41 | 615.13 | 1030.73 | 0.999× | 0.994× | 0.963× | 1.676× |
| All (14) | Both | 603.57 | 599.48 | 585.91 | 592.38 | 1016.69 | 1.007× | 1.019× | 0.989× | 1.716× |
| Prefetch (4) | Forward | 425.11 | 423.38 | 412.65 | 420.82 | 644.71 | 1.004× | 1.010× | 0.981× | 1.532× |
| Prefetch (4) | Reverse | 437.49 | 440.95 | 425.80 | 445.97 | 661.79 | 0.992× | 0.981× | 0.955× | 1.484× |
| Prefetch (4) | Both | 432.68 | 427.20 | 417.51 | 423.92 | 651.50 | 1.013× | 1.021× | 0.985× | 1.537× |
| Other (10) | Forward | 170.42 | 174.29 | 172.10 | 169.11 | 361.55 | 0.978× | 1.008× | 1.018× | 2.138× |
| Other (10) | Reverse | 173.68 | 170.70 | 166.60 | 169.16 | 368.94 | 1.017× | 1.027× | 0.985× | 2.181× |
| Other (10) | Both | 170.89 | 172.29 | 168.39 | 168.47 | 365.19 | 0.992× | 1.014× | 1.000× | 2.168× |

## Within-round comparisons

The CPU column compares guest CPU time for B and C. A positive saving is a median reduction in time relative to B. Wins count all rounds where C was faster than B.

| Query | v47 / A | v47 / C | B / C forward | B / C reverse | B / C | CPU B / C | Saved ms | Wins | DuckDB / C |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Users by OS | 0.987× | 0.993× | 1.049× | 1.028× | 1.034× | 1.008× | +0.59 | 23/40 | 2.146× |
| Users by agent | 0.959× | 0.970× | 0.993× | 0.878× | 0.943× | 0.989× | -1.19 | 16/40 | 2.004× |
| Users by language | 0.979× | 1.051× | 0.958× | 1.035× | 0.990× | 0.992× | -0.17 | 19/40 | 2.332× |
| Users by campaign source | 1.003× | 1.053× | 1.008× | 1.014× | 1.012× | 1.011× | +0.10 | 23/40 | 1.498× |
| Top titles by users | 1.054× | 1.058× | 0.972× | 0.991× | 0.991× | 0.986× | -1.15 | 18/40 | 2.011× |
| Country and OS | 0.946× | 1.014× | 1.089× | 1.023× | 1.067× | 1.074× | +1.34 | 26/40 | 1.303× |
| Minor version and OS | 1.032× | 0.984× | 1.065× | 0.961× | 0.986× | 1.015× | -0.39 | 17/40 | 1.037× |
| Original URL and search engine | 0.987× | 1.005× | 1.006× | 0.928× | 0.985× | 0.981× | -1.52 | 19/40 | 1.129× |
| Distinct original URLs | 1.012× | 0.970× | 1.001× | 0.855× | 0.952× | 0.947× | -3.68 | 15/40 | 1.247× |
| Distinct titles | 1.027× | 0.991× | 1.009× | 0.985× | 0.995× | 0.982× | -0.49 | 20/40 | 1.425× |
| Distinct campaigns | 0.957× | 0.980× | 1.002× | 1.002× | 1.002× | 1.003× | +0.00 | 20/40 | 3.337× |
| Distinct client addresses | 1.003× | 0.986× | 0.999× | 1.013× | 1.002× | 1.012× | +0.02 | 21/40 | 2.628× |
| Referer contains www. | 0.988× | 1.018× | 1.005× | 0.994× | 0.995× | 0.996× | -0.16 | 17/40 | 3.216× |
| Original URL starts with https:// | 1.012× | 1.001× | 0.907× | 1.008× | 0.975× | 0.986× | -0.14 | 17/40 | 3.990× |

[Forward](fieldhint48-a.csv) · [Reverse](fieldhint48-b.csv) · [Drivers](fieldhint48-repeats.sha256)

## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 40 measured rounds, 20 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 14 to 17 in A and 15 to 29 in B.

The 0 included queries from the expanded panel and the 14 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| control-copy | Other inputs | 0.996× | 1.89× | 1.007× | 1.70× | 4/14 |
| direct-index-quiet | Other inputs | 1.014× | 1.94× | 1.030× | 1.74× | 5/14 |
| direct-index-next | Other inputs | 1.005× | 1.92× | 1.019× | 1.72× | 4/14 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 5-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### control-copy

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| check-os | 0.975× | 1.001× | 0.987× | 0.981–1.001× | 0.98× | 2.06× | 0 / 0 |
| check-agent | 1.002× | 0.926× | 0.959× | 0.936–1.010× | 0.99× | 1.97× | 0 / 0 |
| check-language | 0.996× | 0.959× | 0.979× | 0.972–0.994× | 0.98× | 2.23× | 0 / 0 |
| check-source | 1.032× | 0.975× | 1.003× | 0.992–1.032× | 0.99× | 1.46× | 0 / 0 |
| check-visitors | 1.061× | 1.043× | 1.054× | 1.039–1.097× | 1.00× | 1.94× | 0 / 0 |
| check-country | 0.951× | 0.946× | 0.946× | 0.945–0.957× | 0.97× | 1.23× | 0 / 0 |
| check-minor | 1.029× | 1.047× | 1.032× | 1.026–1.038× | 1.01× | 1.03× | 0 / 0 |
| check-pages | 0.971× | 1.031× | 0.987× | 0.976–1.011× | 1.00× | 1.08× | 0 / 0 |
| check-original | 1.002× | 1.022× | 1.012× | 0.985–1.037× | 1.01× | 1.31× | 0 / 0 |
| check-titles | 0.982× | 1.067× | 1.027× | 1.006–1.049× | 1.02× | 1.46× | 0 / 0 |
| check-campaign | 0.955× | 0.968× | 0.957× | 0.954–0.980× | 0.97× | 3.23× | 0 / 0 |
| check-ip | 0.953× | 1.025× | 1.003× | 0.983–1.022× | 0.99× | 2.66× | 0 / 0 |
| check-referer | 0.998× | 0.987× | 0.988× | 0.987–1.009× | 1.01× | 3.14× | 0 / 0 |
| check-prefix | 1.014× | 1.012× | 1.012× | 0.977–1.037× | 0.99× | 4.22× | 0 / 0 |

### direct-index-quiet

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| check-os | 0.996× | 1.033× | 1.016× | 1.014–1.022× | 1.03× | 2.17× | 0 / 0 |
| check-agent | 1.028× | 1.083× | 1.051× | 1.031–1.080× | 1.05× | 2.04× | 0 / 0 |
| check-language | 1.086× | 0.971× | 1.051× | 1.037–1.059× | 1.04× | 2.40× | 0 / 0 |
| check-source | 1.022× | 1.031× | 1.023× | 1.018–1.026× | 0.98× | 1.47× | 0 / 0 |
| check-visitors | 1.029× | 0.994× | 1.006× | 0.993–1.052× | 1.03× | 2.08× | 0 / 0 |
| check-country | 0.985× | 0.956× | 0.985× | 0.985–0.989× | 0.97× | 1.23× | 0 / 0 |
| check-minor | 0.987× | 0.996× | 0.996× | 0.988–1.026× | 1.00× | 1.04× | 0 / 0 |
| check-pages | 1.014× | 1.043× | 1.030× | 1.028–1.043× | 1.03× | 1.11× | 0 / 0 |
| check-original | 1.015× | 1.022× | 1.015× | 0.996–1.031× | 1.02× | 1.32× | 0 / 0 |
| check-titles | 0.949× | 1.042× | 1.015× | 0.994–1.021× | 0.99× | 1.46× | 0 / 0 |
| check-campaign | 0.975× | 0.981× | 0.981× | 0.977–0.991× | 0.98× | 3.20× | 0 / 0 |
| check-ip | 0.968× | 1.054× | 1.010× | 0.989–1.020× | 0.99× | 2.73× | 0 / 0 |
| check-referer | 1.030× | 1.014× | 1.024× | 1.016–1.029× | 1.02× | 3.16× | 0 / 0 |
| check-prefix | 0.992× | 0.987× | 0.992× | 0.979–0.998× | 1.00× | 4.24× | 0 / 0 |

### direct-index-next

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| check-os | 0.959× | 1.044× | 0.993× | 0.987–1.023× | 1.01× | 2.15× | 0 / 0 |
| check-agent | 0.981× | 0.943× | 0.970× | 0.950–0.975× | 1.01× | 2.00× | 0 / 0 |
| check-language | 1.068× | 1.036× | 1.051× | 1.019–1.088× | 1.04× | 2.33× | 0 / 0 |
| check-source | 1.058× | 1.046× | 1.053× | 1.038–1.058× | 1.01× | 1.50× | 0 / 0 |
| check-visitors | 1.100× | 1.031× | 1.058× | 1.027–1.099× | 1.04× | 2.01× | 0 / 0 |
| check-country | 1.055× | 0.937× | 1.014× | 0.985–1.035× | 1.02× | 1.30× | 0 / 0 |
| check-minor | 0.989× | 0.958× | 0.984× | 0.962–0.997× | 0.95× | 1.04× | 0 / 0 |
| check-pages | 1.025× | 0.985× | 1.005× | 0.990–1.015× | 1.02× | 1.13× | 0 / 0 |
| check-original | 0.983× | 0.947× | 0.970× | 0.955–0.992× | 0.98× | 1.25× | 0 / 0 |
| check-titles | 0.896× | 1.043× | 0.991× | 0.976–1.025× | 1.00× | 1.42× | 0 / 0 |
| check-campaign | 0.979× | 0.987× | 0.980× | 0.976–0.997× | 1.00× | 3.34× | 0 / 0 |
| check-ip | 0.983× | 0.999× | 0.986× | 0.978–1.005× | 1.01× | 2.63× | 0 / 0 |
| check-referer | 1.025× | 1.013× | 1.018× | 1.013–1.019× | 1.01× | 3.22× | 0 / 0 |
| check-prefix | 0.943× | 1.018× | 1.001× | 0.992–1.021× | 0.99× | 3.99× | 0 / 0 |

[fieldhint48-a](fieldhint48-a.csv) · [fieldhint48-b](fieldhint48-b.csv)
## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [fieldhint48-a-load](fieldhint48-a-load.csv) | 11 | 0 | 2,246 | 18 | 57,974 | 58,318 | [Before](fieldhint48-a-load-start.txt) · [After](fieldhint48-a-load-end.txt) |
| [fieldhint48-b-load](fieldhint48-b-load.csv) | 214 | 0 | 3,084 | 18 | 72,341 | 68,357 | [Before](fieldhint48-b-load-start.txt) · [After](fieldhint48-b-load-end.txt) |
