# Other 14 queries · repeated within each query

These are single-query repetitions on shards 92–99. In each direction every reader sees the same number of warmups, positions, and previous engines. One DuckDB process per query serves all measured rounds in that direction. The [complete lists](distance48.md) measure a different access pattern.

Readers A, B and C in order are `lend-one`, `lend-pages`, `lend-soon`. These labels stay the same in reverse order. Sums use per-query medians in milliseconds. Ratios above 1 favor the denominator.

| Queries | Order | v47 | A | B | C | DuckDB | v47 / A | v47 / C | B / C | DuckDB / C |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All (14) | Forward | 612.80 | 579.48 | 573.97 | 577.95 | 1034.29 | 1.058× | 1.060× | 0.993× | 1.790× |
| All (14) | Reverse | 640.18 | 636.22 | 638.68 | 626.72 | 1166.64 | 1.006× | 1.021× | 1.019× | 1.862× |
| All (14) | Both | 623.55 | 596.91 | 587.27 | 585.50 | 1096.82 | 1.045× | 1.065× | 1.003× | 1.873× |

## Within-round comparisons

The CPU column compares guest CPU time for B and C. A positive saving is a median reduction in time relative to B. Wins count all rounds where C was faster than B.

| Query | v47 / A | v47 / C | B / C forward | B / C reverse | B / C | CPU B / C | Saved ms | Wins | DuckDB / C |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Users by OS | 1.007× | 1.010× | 1.016× | 1.063× | 1.029× | 1.017× | +0.54 | 25/40 | 2.027× |
| Users by agent | 1.010× | 1.013× | 1.006× | 0.987× | 1.001× | 0.998× | +0.03 | 20/40 | 2.122× |
| Users by language | 0.996× | 0.998× | 1.023× | 0.976× | 1.022× | 1.018× | +0.45 | 22/40 | 2.226× |
| Users by campaign source | 0.965× | 1.008× | 1.056× | 1.070× | 1.059× | 1.036× | +0.64 | 24/40 | 1.480× |
| Top titles by users | 1.054× | 1.081× | 1.001× | 1.112× | 1.031× | 1.028× | +4.69 | 23/40 | 2.197× |
| Country and OS | 0.946× | 0.969× | 0.970× | 0.894× | 0.956× | 0.942× | -1.12 | 15/40 | 1.222× |
| Minor version and OS | 1.053× | 1.059× | 1.118× | 1.035× | 1.076× | 1.062× | +1.91 | 27/40 | 1.022× |
| Original URL and search engine | 0.997× | 1.020× | 0.996× | 1.004× | 1.002× | 1.009× | +0.15 | 21/40 | 1.125× |
| Distinct original URLs | 1.069× | 1.092× | 0.960× | 1.006× | 0.997× | 0.985× | -0.21 | 18/40 | 1.393× |
| Distinct titles | 1.007× | 1.059× | 1.041× | 0.934× | 0.990× | 0.996× | -1.21 | 18/40 | 1.644× |
| Distinct campaigns | 0.989× | 0.956× | 1.038× | 0.950× | 0.995× | 0.996× | -0.01 | 19/40 | 3.303× |
| Distinct client addresses | 1.000× | 0.969× | 0.939× | 0.979× | 0.965× | 1.014× | -0.35 | 14/40 | 2.589× |
| Referer contains www. | 1.005× | 1.006× | 1.004× | 0.985× | 0.997× | 1.001× | -0.12 | 19/40 | 3.142× |
| Original URL starts with https:// | 1.010× | 0.986× | 1.034× | 1.005× | 1.033× | 1.033× | +0.18 | 23/40 | 4.675× |

[Forward](lendfields48-a.csv) · [Reverse](lendfields48-b.csv) · [Drivers](lendfields48-repeats.sha256)

## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 40 measured rounds, 20 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 13 to 18 in A and 14 to 68 in B.

The 0 included queries from the expanded panel and the 14 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| lend-one | Other inputs | 1.007× | 1.95× | 1.045× | 1.84× | 5/14 |
| lend-pages | Other inputs | 1.008× | 1.96× | 1.062× | 1.87× | 4/14 |
| lend-soon | Other inputs | 1.015× | 1.96× | 1.065× | 1.87× | 5/14 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 5-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### lend-one

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| check-os | 0.953× | 1.023× | 1.007× | 0.964–1.014× | 0.99× | 1.99× | 0 / 0 |
| check-agent | 1.009× | 1.018× | 1.010× | 1.008–1.011× | 1.00× | 2.09× | 0 / 0 |
| check-language | 0.996× | 1.039× | 0.996× | 0.984–1.007× | 0.97× | 2.30× | 0 / 0 |
| check-source | 0.972× | 0.926× | 0.965× | 0.954–0.970× | 0.97× | 1.42× | 0 / 0 |
| check-visitors | 1.064× | 1.032× | 1.054× | 1.030–1.062× | 1.02× | 2.19× | 0 / 0 |
| check-country | 0.951× | 0.946× | 0.946× | 0.926–1.002× | 0.96× | 1.20× | 0 / 0 |
| check-minor | 1.104× | 1.041× | 1.053× | 1.040–1.101× | 1.09× | 0.97× | 0 / 0 |
| check-pages | 1.068× | 0.986× | 0.997× | 0.981–1.006× | 1.01× | 1.14× | 0 / 0 |
| check-original | 1.001× | 1.192× | 1.069× | 1.056–1.132× | 0.96× | 1.35× | 0 / 0 |
| check-titles | 1.071× | 0.896× | 1.007× | 0.988–1.043× | 0.93× | 1.56× | 0 / 0 |
| check-campaign | 1.001× | 0.972× | 0.989× | 0.985–0.996× | 1.02× | 3.36× | 0 / 0 |
| check-ip | 1.119× | 0.960× | 1.000× | 0.964–1.015× | 1.00× | 2.68× | 0 / 0 |
| check-referer | 0.999× | 1.028× | 1.005× | 1.003–1.013× | 1.01× | 3.13× | 0 / 0 |
| check-prefix | 1.010× | 1.011× | 1.010× | 0.977–1.036× | 0.97× | 4.79× | 0 / 0 |

### lend-pages

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| check-os | 0.976× | 0.962× | 0.972× | 0.971–0.973× | 0.99× | 1.93× | 0 / 0 |
| check-agent | 1.005× | 1.043× | 1.011× | 1.000–1.016× | 1.01× | 2.13× | 0 / 0 |
| check-language | 0.995× | 0.978× | 0.991× | 0.988–1.001× | 1.00× | 2.16× | 0 / 0 |
| check-source | 0.878× | 1.098× | 0.955× | 0.948–0.980× | 0.96× | 1.40× | 0 / 0 |
| check-visitors | 1.143× | 0.950× | 0.990× | 0.975–1.052× | 1.02× | 2.02× | 0 / 0 |
| check-country | 0.995× | 1.034× | 1.010× | 0.997–1.036× | 1.03× | 1.26× | 0 / 0 |
| check-minor | 0.870× | 1.040× | 0.983× | 0.955–1.020× | 1.01× | 1.02× | 0 / 0 |
| check-pages | 1.034× | 1.027× | 1.028× | 1.020–1.044× | 1.02× | 1.12× | 0 / 0 |
| check-original | 1.141× | 1.203× | 1.179× | 1.141–1.192× | 1.00× | 1.47× | 0 / 0 |
| check-titles | 1.061× | 1.029× | 1.036× | 1.032–1.043× | 0.96× | 1.72× | 0 / 0 |
| check-campaign | 0.986× | 1.004× | 1.003× | 0.980–1.017× | 1.00× | 3.35× | 0 / 0 |
| check-ip | 0.989× | 0.986× | 0.989× | 0.980–0.994× | 1.01× | 2.64× | 0 / 0 |
| check-referer | 1.000× | 0.981× | 0.998× | 0.992–1.008× | 1.00× | 3.24× | 0 / 0 |
| check-prefix | 0.985× | 0.957× | 0.981× | 0.954–0.989× | 0.97× | 4.66× | 0 / 0 |

### lend-soon

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| check-os | 0.982× | 1.030× | 1.010× | 0.989–1.022× | 1.00× | 2.03× | 0 / 0 |
| check-agent | 1.013× | 1.013× | 1.013× | 1.003–1.025× | 1.00× | 2.12× | 0 / 0 |
| check-language | 1.035× | 0.941× | 0.998× | 0.963–1.011× | 1.01× | 2.23× | 0 / 0 |
| check-source | 0.949× | 1.152× | 1.008× | 0.995–1.068× | 1.02× | 1.48× | 0 / 0 |
| check-visitors | 1.076× | 1.083× | 1.081× | 1.048–1.107× | 1.07× | 2.20× | 0 / 0 |
| check-country | 0.927× | 0.969× | 0.969× | 0.950–1.001× | 1.00× | 1.22× | 0 / 0 |
| check-minor | 1.059× | 1.052× | 1.059× | 1.041–1.080× | 1.09× | 1.02× | 0 / 0 |
| check-pages | 1.021× | 1.017× | 1.020× | 1.005–1.026× | 1.00× | 1.13× | 0 / 0 |
| check-original | 1.106× | 1.080× | 1.092× | 1.067–1.121× | 0.96× | 1.39× | 0 / 0 |
| check-titles | 1.113× | 0.857× | 1.059× | 1.039–1.064× | 0.97× | 1.64× | 0 / 0 |
| check-campaign | 0.953× | 0.957× | 0.956× | 0.950–0.963× | 0.98× | 3.30× | 0 / 0 |
| check-ip | 0.953× | 0.970× | 0.969× | 0.949–0.971× | 1.00× | 2.59× | 0 / 0 |
| check-referer | 1.015× | 0.974× | 1.006× | 0.994–1.022× | 1.00× | 3.14× | 0 / 0 |
| check-prefix | 1.015× | 0.914× | 0.986× | 0.932–1.014× | 0.97× | 4.67× | 0 / 0 |

[lendfields48-a](lendfields48-a.csv) · [lendfields48-b](lendfields48-b.csv)
## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [lendfields48-a-load](lendfields48-a-load.csv) | 72 | 32 | 3,474 | 23 | 70,426 | 69,591 | [Before](lendfields48-a-load-start.txt) · [After](lendfields48-a-load-end.txt) |
| [lendfields48-b-load](lendfields48-b-load.csv) | 201 | 457 | 4,587 | 28 | 126,893 | 124,343 | [Before](lendfields48-b-load-start.txt) · [After](lendfields48-b-load-end.txt) |
