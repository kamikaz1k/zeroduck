## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 24 measured rounds, 12 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 11 to 38 in A and 14 to 26 in B.

The 6 included queries from the expanded panel and the 15 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| start-one | Panel cases | 0.969× | 1.86× | 1.081× | 1.86× | 0/6 |
| start-one | Other inputs | 0.986× | 1.08× | 1.046× | 0.76× | 4/15 |
| start-two | Panel cases | 1.004× | 1.91× | 1.063× | 1.83× | 2/6 |
| start-two | Other inputs | 1.002× | 1.09× | 1.036× | 0.75× | 4/15 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 4-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### start-one

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 0.999× | 0.972× | 0.977× | 0.973–0.991× | 0.99× | 1.63× | 0 / 0 |
| Q13 phrase ranking | 0.974× | 1.036× | 1.010× | 0.976–1.024× | 1.01× | 1.58× | 0 / 0 |
| Q14 distinct users by phrase | 0.894× | 1.047× | 1.011× | 0.988–1.024× | 1.02× | 2.28× | 3 / 2 |
| Q15 engine and phrase ranking | 0.985× | 1.247× | 1.031× | 1.002–1.064× | 1.03× | 1.66× | 0 / 0 |
| phrases8 | 0.821× | 0.886× | 0.873× | 0.855–0.884× | 0.84× | 1.13× | 0 / 0 |
| top8 | 0.904× | 0.905× | 0.905× | 0.903–0.906× | 0.87× | 1.12× | 0 / 0 |
| Q37 URL ranking | 0.826× | 0.844× | 0.833× | 0.827–0.844× | 0.83× | 1.78× | 0 / 0 |
| Q38 Title ranking | 0.978× | 0.930× | 0.966× | 0.957–0.985× | 0.99× | 2.40× | 0 / 0 |
| exact-Title-8 | 0.955× | 0.964× | 0.964× | 0.950–0.968× | 0.94× | 1.39× | 0 / 0 |
| exact-URL-8 | 0.914× | 0.926× | 0.926× | 0.913–0.936× | 0.93× | 1.32× | 0 / 0 |
| exact-Referer-8 | 0.977× | 0.969× | 0.977× | 0.963–0.979× | 0.95× | 1.31× | 0 / 0 |
| short-be3-exact | 0.897× | 0.943× | 0.928× | 0.924–0.938× | 0.96× | 2.10× | 0 / 0 |
| self-many-exact | 1.087× | 1.039× | 1.059× | 1.054–1.065× | 1.05× | 1.34× | 0 / 0 |
| self-hot-group | 1.040× | 0.980× | 1.018× | 0.980–1.022× | 0.97× | 1.77× | 0 / 0 |
| self-many-group | 0.955× | 1.042× | 1.034× | 1.018–1.042× | 1.05× | 0.99× | 0 / 0 |
| self-spread-group | 1.014× | 0.965× | 1.002× | 0.982–1.007× | 1.00× | 1.50× | 0 / 0 |
| short-collisions-exact | 1.110× | 1.008× | 1.072× | 1.052–1.077× | 1.04× | 1.14× | 0 / 0 |
| large-4-exact | 0.958× | 0.969× | 0.961× | 0.958–0.971× | 0.97× | 0.73× | 0 / 0 |
| large-8-exact | 1.068× | 1.006× | 1.053× | 1.016–1.102× | 1.07× | 0.68× | 0 / 0 |
| large-17-group | 0.981× | 0.982× | 0.981× | 0.954–1.032× | 0.98× | 0.64× | 0 / 0 |
| large-27-exact | 1.063× | 1.103× | 1.063× | 1.058–1.119× | 1.06× | 0.42× | 0 / 0 |

### start-two

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 0.986× | 0.961× | 0.968× | 0.948–1.001× | 0.99× | 1.58× | 0 / 0 |
| Q13 phrase ranking | 0.957× | 1.059× | 1.017× | 0.944–1.059× | 0.98× | 1.62× | 0 / 1 |
| Q14 distinct users by phrase | 1.021× | 1.030× | 1.030× | 1.021–1.054× | 1.05× | 2.30× | 3 / 3 |
| Q15 engine and phrase ranking | 0.979× | 1.146× | 1.029× | 0.996–1.043× | 1.02× | 1.63× | 0 / 0 |
| phrases8 | 0.863× | 0.920× | 0.914× | 0.911–0.924× | 0.94× | 1.16× | 0 / 0 |
| top8 | 0.906× | 0.921× | 0.917× | 0.916–0.921× | 0.92× | 1.12× | 0 / 0 |
| Q37 URL ranking | 0.966× | 0.963× | 0.965× | 0.964–0.966× | 0.97× | 2.01× | 0 / 0 |
| Q38 Title ranking | 1.025× | 1.003× | 1.017× | 1.012–1.025× | 1.02× | 2.49× | 0 / 0 |
| exact-Title-8 | 0.971× | 1.014× | 0.990× | 0.973–1.010× | 0.98× | 1.42× | 0 / 0 |
| exact-URL-8 | 0.976× | 0.959× | 0.974× | 0.970–0.976× | 0.98× | 1.36× | 0 / 0 |
| exact-Referer-8 | 1.059× | 0.956× | 1.001× | 0.976–1.032× | 0.97× | 1.39× | 0 / 0 |
| short-be3-exact | 0.961× | 1.008× | 0.994× | 0.977–1.008× | 0.98× | 2.27× | 0 / 0 |
| self-many-exact | 1.069× | 1.009× | 1.040× | 1.001–1.087× | 1.02× | 1.33× | 0 / 0 |
| self-hot-group | 1.059× | 1.010× | 1.033× | 1.010–1.047× | 1.03× | 1.57× | 0 / 0 |
| self-many-group | 0.921× | 1.026× | 1.004× | 0.985–1.013× | 1.02× | 0.93× | 0 / 0 |
| self-spread-group | 0.975× | 0.976× | 0.975× | 0.974–0.977× | 0.98× | 1.49× | 0 / 0 |
| short-collisions-exact | 1.088× | 0.990× | 1.020× | 1.008–1.025× | 1.02× | 1.18× | 0 / 0 |
| large-4-exact | 0.948× | 1.017× | 1.017× | 0.996–1.037× | 0.99× | 0.77× | 0 / 0 |
| large-8-exact | 1.008× | 0.995× | 0.995× | 0.995–1.008× | 1.04× | 0.64× | 0 / 0 |
| large-17-group | 1.101× | 1.051× | 1.093× | 1.088–1.101× | 1.09× | 0.66× | 0 / 0 |
| large-27-exact | 1.060× | 1.086× | 1.075× | 1.060–1.080× | 1.07× | 0.41× | 0 / 0 |

[starts48-a](starts48-a.csv) · [starts48-b](starts48-b.csv)
