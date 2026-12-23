## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 24 measured rounds, 12 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 14 to 460 in A and 375 to 515 in B.

The 3 included queries from the expanded panel and the 17 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| reduce-index | Panel cases | 1.034× | 2.31× | 0.958× | 2.07× | 2/3 |
| reduce-index | Other inputs | 1.021× | 1.40× | 0.985× | 1.10× | 6/17 |
| reduce-offset | Panel cases | 1.000× | 2.25× | 0.935× | 2.02× | 1/3 |
| reduce-offset | Other inputs | 1.020× | 1.38× | 0.980× | 1.10× | 6/17 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 4-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### reduce-index

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q9 distinct users by region | 1.147× | 1.286× | 1.149× | 1.147–1.163× | 1.16× | 2.15× | 0 / 0 |
| Q11 distinct users by model | 1.006× | 1.001× | 1.006× | 0.996–1.008× | 0.99× | 2.45× | 0 / 0 |
| Q14 distinct users by phrase | 0.956× | 0.956× | 0.956× | 0.899–1.010× | 0.96× | 2.35× | 2 / 0 |
| report-Q9-8 | 0.880× | 1.017× | 0.980× | 0.926–1.005× | 0.98× | 1.30× | 1 / 0 |
| report-Q11-8 | 1.000× | 1.061× | 1.011× | 1.001–1.016× | 0.99× | 1.49× | 0 / 0 |
| report-Q14-8 | 0.967× | 0.983× | 0.976× | 0.967–0.983× | 0.97× | 1.62× | 0 / 0 |
| pairs-runs | 0.974× | 1.049× | 1.027× | 1.010–1.040× | 1.03× | 2.30× | 0 / 0 |
| pairs-shuffled | 1.106× | 1.089× | 1.105× | 1.099–1.106× | 1.07× | 1.46× | 0 / 0 |
| pairs-taxi | 1.085× | 1.023× | 1.031× | 1.030–1.044× | 1.03× | 0.58× | 0 / 0 |
| pairs-quantity | 0.876× | 1.004× | 0.976× | 0.876–1.004× | 0.98× | 0.92× | 0 / 0 |
| pairs-regions | 1.034× | 0.981× | 1.021× | 0.946–1.037× | 0.96× | 0.86× | 0 / 0 |
| pairs-engine | 1.120× | 1.161× | 1.131× | 1.120–1.156× | 1.10× | 1.84× | 0 / 0 |
| pairs-counter | 0.944× | 1.011× | 0.949× | 0.909–0.981× | 0.94× | 1.85× | 0 / 0 |
| pairs-refresh | 1.045× | 0.966× | 0.995× | 0.936–1.013× | 1.03× | 1.30× | 0 / 0 |
| distinct-wide | 1.254× | 1.081× | 1.115× | 1.085–1.209× | 1.08× | 1.92× | 0 / 0 |
| distinct-sparse | 0.937× | 1.080× | 0.977× | 0.962–1.026× | 1.03× | 1.04× | 0 / 0 |
| distinct-hot | 1.112× | 1.207× | 1.126× | 1.101–1.170× | 1.14× | 2.18× | 0 / 0 |
| users8 | 0.915× | 0.976× | 0.952× | 0.915–0.976× | 0.99× | 2.44× | 0 / 0 |
| distinct-one | 0.978× | 1.013× | 0.998× | 0.978–1.016× | 0.96× | 1.16× | 0 / 0 |
| report-Q15-8 | 0.979× | 1.069× | 1.019× | 0.980–1.069× | 1.04× | 1.08× | 0 / 0 |

### reduce-offset

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q9 distinct users by region | 0.975× | 1.044× | 0.991× | 0.975–1.018× | 0.97× | 1.92× | 0 / 0 |
| Q11 distinct users by model | 1.021× | 1.032× | 1.021× | 1.019–1.024× | 1.01× | 2.68× | 0 / 0 |
| Q14 distinct users by phrase | 1.012× | 0.979× | 0.989× | 0.929–1.013× | 0.93× | 2.23× | 2 / 4 |
| report-Q9-8 | 0.910× | 1.055× | 0.996× | 0.927–1.012× | 0.99× | 1.26× | 1 / 0 |
| report-Q11-8 | 0.920× | 1.014× | 0.962× | 0.940–0.996× | 0.98× | 1.41× | 0 / 0 |
| report-Q14-8 | 0.988× | 0.990× | 0.988× | 0.974–1.003× | 0.99× | 1.66× | 0 / 0 |
| pairs-runs | 1.025× | 1.022× | 1.025× | 1.019–1.029× | 1.03× | 2.28× | 0 / 0 |
| pairs-shuffled | 1.056× | 1.086× | 1.071× | 1.056–1.072× | 1.07× | 1.43× | 0 / 0 |
| pairs-taxi | 1.142× | 1.045× | 1.058× | 1.045–1.097× | 1.05× | 0.59× | 0 / 0 |
| pairs-quantity | 0.863× | 0.931× | 0.920× | 0.873–0.931× | 0.90× | 0.81× | 0 / 0 |
| pairs-regions | 1.039× | 0.977× | 1.009× | 0.986–1.022× | 0.97× | 0.87× | 0 / 0 |
| pairs-engine | 1.021× | 1.093× | 1.052× | 1.021–1.067× | 1.07× | 1.69× | 0 / 0 |
| pairs-counter | 0.945× | 0.972× | 0.956× | 0.907–0.975× | 1.02× | 1.91× | 0 / 0 |
| pairs-refresh | 1.176× | 1.023× | 1.094× | 1.024–1.201× | 1.11× | 1.28× | 0 / 0 |
| distinct-wide | 1.145× | 0.822× | 1.058× | 0.965–1.067× | 0.99× | 1.68× | 0 / 0 |
| distinct-sparse | 0.984× | 1.071× | 1.044× | 1.034–1.064× | 1.05× | 1.10× | 0 / 0 |
| distinct-hot | 0.980× | 1.084× | 1.009× | 0.984–1.031× | 1.01× | 2.03× | 0 / 0 |
| users8 | 1.000× | 0.997× | 0.997× | 0.983–1.003× | 0.98× | 2.53× | 0 / 0 |
| distinct-one | 1.006× | 1.019× | 1.017× | 0.990–1.040× | 0.94× | 1.23× | 0 / 0 |
| report-Q15-8 | 1.267× | 0.994× | 1.101× | 1.044–1.184× | 1.05× | 1.19× | 0 / 0 |

[index48-a](index48-a.csv) · [index48-b](index48-b.csv)
