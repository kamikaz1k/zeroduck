# Other 14 queries · repeated within each query

These are single-query repetitions on shards 92–99. In each direction every reader sees the same number of warmups, positions, and previous engines. One DuckDB process per query serves all measured rounds in that direction. The [complete lists](distance48.md) measure a different access pattern.

Readers A, B and C in order are `direct-index-next`, `lend-fixed`, `direct-lend`. These labels stay the same in reverse order. Sums use per-query medians in milliseconds. Ratios above 1 favor the denominator.

| Queries | Order | v47 | A | B | C | DuckDB | v47 / A | v47 / C | B / C | DuckDB / C |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All (14) | Forward | 612.04 | 602.49 | 587.16 | 600.22 | 1057.33 | 1.016× | 1.020× | 0.978× | 1.762× |
| All (14) | Reverse | 566.11 | 562.81 | 555.14 | 557.84 | 975.53 | 1.006× | 1.015× | 0.995× | 1.749× |
| All (14) | Both | 583.41 | 579.37 | 565.64 | 572.86 | 985.62 | 1.007× | 1.018× | 0.987× | 1.721× |

## Within-round comparisons

The CPU column compares guest CPU time for B and C. A positive saving is a median reduction in time relative to B. Wins count all rounds where C was faster than B.

| Query | v47 / A | v47 / C | B / C forward | B / C reverse | B / C | CPU B / C | Saved ms | Wins | DuckDB / C |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Users by OS | 1.001× | 1.014× | 1.034× | 1.039× | 1.034× | 1.030× | +0.57 | 25/40 | 2.050× |
| Users by agent | 0.959× | 1.000× | 1.020× | 1.043× | 1.034× | 1.013× | +0.63 | 22/40 | 2.159× |
| Users by language | 1.063× | 1.056× | 1.095× | 1.076× | 1.081× | 1.050× | +1.53 | 32/40 | 2.377× |
| Users by campaign source | 0.964× | 0.968× | 0.980× | 0.960× | 0.964× | 0.964× | -0.35 | 17/40 | 1.400× |
| Top titles by users | 1.023× | 0.986× | 1.030× | 0.998× | 1.015× | 1.023× | +1.83 | 21/40 | 2.020× |
| Country and OS | 1.039× | 1.094× | 1.031× | 0.927× | 0.954× | 0.949× | -0.75 | 18/40 | 1.230× |
| Minor version and OS | 1.053× | 1.036× | 0.951× | 0.942× | 0.947× | 0.941× | -1.55 | 17/40 | 0.996× |
| Original URL and search engine | 1.068× | 1.037× | 0.968× | 1.048× | 1.013× | 1.029× | +1.57 | 23/40 | 1.090× |
| Distinct original URLs | 1.026× | 1.069× | 0.966× | 0.942× | 0.957× | 0.967× | -3.19 | 14/40 | 1.351× |
| Distinct titles | 0.966× | 1.049× | 1.017× | 0.964× | 0.993× | 0.979× | -0.56 | 19/40 | 1.582× |
| Distinct campaigns | 1.009× | 0.977× | 1.000× | 0.963× | 0.984× | 0.982× | -0.03 | 19/40 | 3.186× |
| Distinct client addresses | 1.015× | 0.987× | 0.993× | 1.017× | 1.004× | 0.995× | +0.04 | 21/40 | 2.656× |
| Referer contains www. | 0.996× | 0.994× | 0.946× | 0.995× | 0.965× | 0.975× | -1.58 | 17/40 | 3.113× |
| Original URL starts with https:// | 0.996× | 1.002× | 1.024× | 1.015× | 1.020× | 0.999× | +0.10 | 23/40 | 4.834× |

[Forward](blendRepeat48-a.csv) · [Reverse](blendRepeat48-b.csv) · [Drivers](blendRepeat48-repeats.sha256)

## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 40 measured rounds, 20 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 13 to 17 in A and 12 to 16 in B.

The 0 included queries from the expanded panel and the 14 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| direct-index-next | Other inputs | 1.012× | 1.94× | 1.007× | 1.70× | 5/14 |
| lend-fixed | Other inputs | 1.019× | 1.94× | 1.031× | 1.74× | 5/14 |
| direct-lend | Other inputs | 1.019× | 1.94× | 1.018× | 1.72× | 7/14 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 5-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### direct-index-next

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| check-os | 1.000× | 1.001× | 1.001× | 0.997–1.003× | 1.02× | 2.01× | 0 / 0 |
| check-agent | 0.925× | 0.982× | 0.959× | 0.944–0.982× | 0.95× | 2.00× | 0 / 0 |
| check-language | 1.119× | 1.033× | 1.063× | 1.045–1.069× | 1.06× | 2.40× | 0 / 0 |
| check-source | 0.954× | 1.047× | 0.964× | 0.955–0.973× | 1.01× | 1.38× | 0 / 0 |
| check-visitors | 1.000× | 1.034× | 1.023× | 1.015–1.029× | 1.01× | 2.11× | 0 / 1 |
| check-country | 0.924× | 1.100× | 1.039× | 0.946–1.076× | 1.02× | 1.26× | 0 / 0 |
| check-minor | 1.113× | 0.968× | 1.053× | 0.970–1.082× | 1.06× | 1.04× | 0 / 0 |
| check-pages | 1.127× | 1.013× | 1.068× | 1.019–1.075× | 1.06× | 1.13× | 1 / 0 |
| check-original | 1.008× | 1.031× | 1.026× | 1.008–1.028× | 1.01× | 1.27× | 0 / 0 |
| check-titles | 0.992× | 0.931× | 0.966× | 0.947–0.976× | 0.98× | 1.45× | 0 / 0 |
| check-campaign | 1.042× | 0.975× | 1.009× | 0.979–1.023× | 0.98× | 3.40× | 0 / 0 |
| check-ip | 1.025× | 1.003× | 1.015× | 1.011–1.020× | 1.01× | 2.69× | 0 / 0 |
| check-referer | 0.989× | 1.000× | 0.996× | 0.994–1.002× | 1.01× | 3.13× | 0 / 0 |
| check-prefix | 0.996× | 0.991× | 0.996× | 0.980–1.024× | 1.01× | 4.81× | 0 / 0 |

### lend-fixed

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| check-os | 0.987× | 0.983× | 0.984× | 0.984–0.986× | 0.99× | 2.00× | 0 / 0 |
| check-agent | 0.981× | 0.994× | 0.994× | 0.982–0.995× | 1.00× | 2.06× | 0 / 0 |
| check-language | 1.028× | 0.973× | 0.980× | 0.975–1.006× | 1.00× | 2.25× | 0 / 0 |
| check-source | 0.984× | 0.997× | 0.994× | 0.975–1.000× | 1.01× | 1.38× | 0 / 0 |
| check-visitors | 0.992× | 1.003× | 1.003× | 0.980–1.004× | 1.00× | 2.01× | 0 / 0 |
| check-country | 1.008× | 1.159× | 1.092× | 1.055–1.139× | 1.04× | 1.27× | 0 / 0 |
| check-minor | 1.082× | 0.989× | 1.013× | 0.968–1.075× | 1.05× | 0.99× | 0 / 0 |
| check-pages | 1.136× | 1.002× | 1.030× | 1.028–1.032× | 1.04× | 1.13× | 1 / 1 |
| check-original | 1.107× | 1.107× | 1.107× | 1.101–1.113× | 1.01× | 1.40× | 0 / 0 |
| check-titles | 1.113× | 1.062× | 1.071× | 1.056–1.103× | 0.98× | 1.64× | 0 / 0 |
| check-campaign | 1.030× | 0.969× | 1.010× | 0.980–1.029× | 0.99× | 3.31× | 0 / 0 |
| check-ip | 0.966× | 1.013× | 1.002× | 0.976–1.014× | 1.00× | 2.68× | 0 / 0 |
| check-referer | 1.005× | 1.000× | 1.003× | 0.999–1.006× | 1.01× | 3.14× | 0 / 0 |
| check-prefix | 0.994× | 0.993× | 0.994× | 0.983–1.001× | 0.99× | 4.61× | 0 / 0 |

### direct-lend

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| check-os | 0.999× | 1.019× | 1.014× | 1.009–1.019× | 1.01× | 2.05× | 0 / 0 |
| check-agent | 0.998× | 1.029× | 1.000× | 1.000–1.004× | 1.00× | 2.16× | 0 / 0 |
| check-language | 1.057× | 1.055× | 1.056× | 1.050–1.062× | 1.06× | 2.38× | 0 / 0 |
| check-source | 0.988× | 0.941× | 0.968× | 0.948–0.994× | 1.00× | 1.40× | 0 / 0 |
| check-visitors | 0.915× | 1.012× | 0.986× | 0.963–1.012× | 1.01× | 2.02× | 0 / 0 |
| check-country | 1.075× | 1.101× | 1.094× | 1.048–1.110× | 0.99× | 1.23× | 0 / 0 |
| check-minor | 1.065× | 1.036× | 1.036× | 1.029–1.050× | 1.02× | 1.00× | 0 / 0 |
| check-pages | 1.028× | 1.037× | 1.037× | 1.037–1.038× | 1.07× | 1.09× | 1 / 0 |
| check-original | 1.064× | 1.080× | 1.069× | 1.048–1.106× | 0.98× | 1.35× | 0 / 0 |
| check-titles | 1.083× | 1.007× | 1.049× | 1.043–1.059× | 0.97× | 1.58× | 0 / 0 |
| check-campaign | 0.993× | 0.957× | 0.977× | 0.974–0.977× | 1.00× | 3.19× | 0 / 0 |
| check-ip | 1.006× | 0.978× | 0.987× | 0.979–1.025× | 1.00× | 2.66× | 0 / 0 |
| check-referer | 0.928× | 1.001× | 0.994× | 0.946–0.999× | 0.99× | 3.11× | 0 / 0 |
| check-prefix | 1.003× | 1.002× | 1.002× | 1.000–1.018× | 1.00× | 4.83× | 0 / 0 |

[blendRepeat48-a](blendRepeat48-a.csv) · [blendRepeat48-b](blendRepeat48-b.csv)
## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [blendRepeat48-a-load](blendRepeat48-a-load.csv) | 682 | 228 | 2,868 | 21 | 59,312 | 59,522 | [Before](blendRepeat48-a-load-start.txt) · [After](blendRepeat48-a-load-end.txt) |
| [blendRepeat48-b-load](blendRepeat48-b-load.csv) | 517 | 246 | 2,295 | 15 | 44,403 | 44,288 | [Before](blendRepeat48-b-load-start.txt) · [After](blendRepeat48-b-load-end.txt) |
