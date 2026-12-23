## Paired diagnostics against v46 and DuckDB

Apple guest, local files. Each case includes 24 measured rounds, 12 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 10 to 13 in A and 11 to 23 in B.

The 3 included queries from the expanded panel and the 17 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| log-slim | Panel cases | 1.012× | 2.15× | 1.025× | 2.13× | 1/3 |
| log-slim | Other inputs | 1.009× | 1.36× | 0.991× | 0.99× | 9/17 |
| log-tight | Panel cases | 1.019× | 2.17× | 1.019× | 2.12× | 2/3 |
| log-tight | Other inputs | 1.016× | 1.39× | 1.005× | 1.01× | 12/17 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 4-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### log-slim

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q9 distinct users by region | 1.014× | 1.118× | 1.068× | 1.030–1.092× | 1.04× | 2.07× | 0 / 0 |
| Q11 distinct users by model | 1.002× | 0.987× | 0.996× | 0.985–1.025× | 0.99× | 2.21× | 0 / 0 |
| Q14 distinct users by phrase | 0.988× | 0.955× | 0.974× | 0.941–1.005× | 0.97× | 2.15× | 1 / 4 |
| report-Q9-8 | 0.974× | 0.999× | 0.993× | 0.984–0.999× | 0.98× | 1.24× | 0 / 0 |
| report-Q11-8 | 1.028× | 1.011× | 1.016× | 1.006–1.029× | 1.03× | 1.41× | 0 / 0 |
| report-Q14-8 | 1.023× | 0.981× | 1.014× | 0.992–1.015× | 0.99× | 1.53× | 0 / 0 |
| pairs-runs | 0.982× | 0.984× | 0.982× | 0.976–0.992× | 0.99× | 2.17× | 0 / 0 |
| pairs-shuffled | 1.005× | 1.020× | 1.009× | 1.003–1.015× | 0.98× | 1.34× | 0 / 0 |
| pairs-taxi | 1.071× | 1.048× | 1.065× | 1.046–1.076× | 1.03× | 0.61× | 0 / 0 |
| pairs-quantity | 0.983× | 1.009× | 0.996× | 0.966–1.009× | 0.99× | 0.83× | 0 / 0 |
| pairs-regions | 1.022× | 1.018× | 1.018× | 1.014–1.028× | 1.02× | 0.81× | 0 / 0 |
| pairs-engine | 1.014× | 1.023× | 1.018× | 1.015–1.020× | 1.02× | 1.77× | 0 / 0 |
| pairs-counter | 0.995× | 1.015× | 0.999× | 0.995–1.009× | 0.99× | 1.89× | 0 / 0 |
| pairs-refresh | 1.037× | 1.020× | 1.037× | 1.019–1.041× | 1.02× | 1.43× | 0 / 0 |
| distinct-wide | 1.020× | 0.983× | 1.007× | 0.990–1.020× | 0.95× | 1.84× | 0 / 0 |
| distinct-sparse | 1.012× | 1.028× | 1.021× | 1.012–1.025× | 1.01× | 1.08× | 0 / 0 |
| distinct-hot | 0.971× | 0.991× | 0.981× | 0.978–0.999× | 0.97× | 1.97× | 0 / 0 |
| users8 | 0.979× | 0.986× | 0.984× | 0.968–0.988× | 0.99× | 2.48× | 0 / 0 |
| distinct-one | 1.003× | 1.012× | 1.010× | 1.004–1.018× | 1.00× | 1.21× | 0 / 0 |
| report-Q15-8 | 1.007× | 1.002× | 1.005× | 0.999–1.008× | 1.00× | 1.08× | 0 / 0 |

### log-tight

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q9 distinct users by region | 1.025× | 1.080× | 1.062× | 1.039–1.117× | 1.05× | 2.23× | 0 / 0 |
| Q11 distinct users by model | 1.003× | 1.053× | 1.027× | 1.007–1.049× | 1.01× | 2.18× | 0 / 0 |
| Q14 distinct users by phrase | 1.009× | 0.855× | 0.970× | 0.919–1.005× | 0.95× | 2.10× | 1 / 5 |
| report-Q9-8 | 0.985× | 1.017× | 0.999× | 0.991–1.007× | 1.01× | 1.23× | 0 / 0 |
| report-Q11-8 | 0.980× | 1.016× | 0.980× | 0.978–0.997× | 0.98× | 1.44× | 0 / 0 |
| report-Q14-8 | 1.002× | 1.008× | 1.005× | 1.001–1.011× | 0.99× | 1.50× | 0 / 0 |
| pairs-runs | 0.995× | 0.988× | 0.995× | 0.989–1.000× | 1.00× | 2.11× | 0 / 0 |
| pairs-shuffled | 1.035× | 1.036× | 1.035× | 1.033–1.038× | 1.01× | 1.40× | 0 / 0 |
| pairs-taxi | 1.119× | 1.075× | 1.086× | 1.075–1.104× | 1.08× | 0.61× | 0 / 0 |
| pairs-quantity | 0.937× | 0.883× | 0.931× | 0.921–0.937× | 0.93× | 0.90× | 0 / 0 |
| pairs-regions | 1.012× | 1.026× | 1.021× | 1.012–1.026× | 1.03× | 0.81× | 0 / 0 |
| pairs-engine | 1.011× | 1.060× | 1.029× | 1.016–1.039× | 1.03× | 1.81× | 0 / 0 |
| pairs-counter | 1.018× | 1.018× | 1.018× | 1.014–1.022× | 1.01× | 1.93× | 0 / 0 |
| pairs-refresh | 1.064× | 1.077× | 1.066× | 1.064–1.074× | 1.04× | 1.47× | 0 / 0 |
| distinct-wide | 1.033× | 1.043× | 1.043× | 1.024–1.061× | 1.00× | 1.98× | 0 / 0 |
| distinct-sparse | 1.001× | 0.987× | 0.987× | 0.975–1.015× | 1.02× | 1.08× | 0 / 0 |
| distinct-hot | 1.000× | 1.051× | 1.012× | 0.993–1.024× | 0.98× | 1.97× | 0 / 0 |
| users8 | 1.032× | 1.034× | 1.032× | 1.029–1.034× | 1.01× | 2.57× | 0 / 0 |
| distinct-one | 1.005× | 1.051× | 1.035× | 1.017–1.040× | 1.01× | 1.22× | 0 / 0 |
| report-Q15-8 | 1.009× | 1.013× | 1.009× | 1.003–1.019× | 1.01× | 1.10× | 0 / 0 |

[slim47-a](slim47-a.csv) · [slim47-b](slim47-b.csv)
