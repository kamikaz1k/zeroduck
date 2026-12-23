## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 40 measured rounds, 20 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 15 to 23 in A and 13 to 16 in B.

The 3 included queries from the expanded panel and the 17 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| append-fall | Panel cases | 1.021× | 2.21× | 1.035× | 2.40× | 1/3 |
| append-fall | Other inputs | 0.995× | 1.40× | 0.961× | 1.06× | 6/17 |
| append-stream | Panel cases | 1.009× | 2.20× | 1.017× | 2.36× | 1/3 |
| append-stream | Other inputs | 0.999× | 1.39× | 0.924× | 1.02× | 2/17 |
| append-ahead | Panel cases | 1.014× | 2.15× | 1.003× | 2.33× | 0/3 |
| append-ahead | Other inputs | 1.005× | 1.40× | 0.963× | 1.06× | 7/17 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 5-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### append-fall

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q9 distinct users by region | 1.025× | 1.022× | 1.024× | 1.010–1.037× | 1.01× | 1.99× | 0 / 0 |
| Q11 distinct users by model | 0.997× | 0.987× | 0.995× | 0.977–0.999× | 0.99× | 2.25× | 0 / 0 |
| Q14 distinct users by phrase | 1.067× | 0.987× | 1.044× | 1.036–1.087× | 1.03× | 2.41× | 1 / 0 |
| report-Q9-8 | 0.980× | 1.002× | 0.999× | 0.993–1.004× | 1.00× | 1.25× | 0 / 0 |
| report-Q11-8 | 0.983× | 0.984× | 0.984× | 0.977–0.990× | 0.98× | 1.43× | 0 / 0 |
| report-Q14-8 | 1.032× | 0.999× | 1.008× | 0.994–1.029× | 1.01× | 1.65× | 0 / 0 |
| pairs-runs | 0.993× | 0.985× | 0.991× | 0.987–0.994× | 0.99× | 2.20× | 0 / 0 |
| pairs-shuffled | 1.060× | 1.004× | 1.016× | 1.011–1.021× | 1.01× | 1.37× | 0 / 0 |
| pairs-taxi | 1.020× | 0.988× | 1.003× | 0.996–1.024× | 1.00× | 0.57× | 0 / 0 |
| pairs-quantity | 0.879× | 0.932× | 0.897× | 0.888–0.957× | 0.89× | 0.97× | 0 / 0 |
| pairs-regions | 0.966× | 0.996× | 0.990× | 0.976–0.999× | 0.98× | 0.82× | 0 / 0 |
| pairs-engine | 1.001× | 1.018× | 1.005× | 0.998–1.017× | 1.00× | 1.74× | 0 / 0 |
| pairs-counter | 0.960× | 1.002× | 0.978× | 0.969–0.998× | 1.00× | 1.89× | 0 / 0 |
| pairs-refresh | 1.006× | 1.009× | 1.006× | 1.000–1.011× | 1.01× | 1.39× | 0 / 0 |
| distinct-wide | 0.968× | 0.968× | 0.968× | 0.962–0.991× | 0.98× | 1.94× | 0 / 0 |
| distinct-sparse | 1.005× | 1.026× | 1.017× | 1.000–1.026× | 1.01× | 1.11× | 0 / 0 |
| distinct-hot | 1.041× | 1.033× | 1.034× | 1.033–1.036× | 1.01× | 2.03× | 0 / 0 |
| users8 | 1.047× | 1.029× | 1.036× | 1.027–1.046× | 1.01× | 2.50× | 0 / 0 |
| distinct-one | 1.026× | 0.994× | 1.010× | 0.994–1.024× | 1.02× | 1.24× | 0 / 0 |
| report-Q15-8 | 1.009× | 0.978× | 0.990× | 0.989–0.990× | 1.00× | 1.21× | 0 / 0 |

### append-stream

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q9 distinct users by region | 0.958× | 1.014× | 0.992× | 0.966–1.005× | 1.01× | 2.01× | 0 / 0 |
| Q11 distinct users by model | 0.997× | 0.999× | 0.997× | 0.991–1.012× | 1.01× | 2.28× | 0 / 0 |
| Q14 distinct users by phrase | 1.058× | 1.033× | 1.039× | 1.022–1.082× | 1.04× | 2.33× | 1 / 1 |
| report-Q9-8 | 0.973× | 0.995× | 0.995× | 0.982–1.004× | 0.99× | 1.24× | 0 / 0 |
| report-Q11-8 | 1.000× | 1.022× | 1.013× | 1.002–1.021× | 1.00× | 1.46× | 0 / 0 |
| report-Q14-8 | 1.038× | 0.985× | 1.023× | 1.005–1.029× | 1.01× | 1.71× | 0 / 0 |
| pairs-runs | 0.992× | 0.998× | 0.993× | 0.991–1.003× | 1.01× | 2.17× | 0 / 0 |
| pairs-shuffled | 1.114× | 0.998× | 1.038× | 1.015–1.046× | 1.02× | 1.37× | 0 / 0 |
| pairs-taxi | 1.021× | 0.981× | 1.003× | 0.981–1.010× | 1.01× | 0.56× | 0 / 0 |
| pairs-quantity | 0.901× | 0.910× | 0.910× | 0.874–0.934× | 0.91× | 0.91× | 0 / 0 |
| pairs-regions | 0.941× | 1.006× | 0.965× | 0.958–0.979× | 0.96× | 0.77× | 0 / 0 |
| pairs-engine | 1.007× | 1.013× | 1.012× | 1.001–1.014× | 1.00× | 1.74× | 0 / 0 |
| pairs-counter | 0.996× | 1.015× | 1.012× | 0.997–1.018× | 1.00× | 1.92× | 0 / 0 |
| pairs-refresh | 0.995× | 1.005× | 0.999× | 0.995–1.002× | 1.00× | 1.37× | 0 / 0 |
| distinct-wide | 0.933× | 0.986× | 0.960× | 0.902–1.017× | 0.99× | 1.88× | 0 / 0 |
| distinct-sparse | 1.003× | 0.992× | 0.999× | 0.980–1.012× | 0.98× | 1.10× | 0 / 0 |
| distinct-hot | 0.954× | 1.043× | 1.005× | 0.997–1.035× | 1.01× | 1.96× | 0 / 0 |
| users8 | 1.046× | 1.056× | 1.046× | 1.017–1.062× | 1.00× | 2.53× | 0 / 0 |
| distinct-one | 1.037× | 0.981× | 1.019× | 0.998–1.029× | 1.00× | 1.23× | 0 / 0 |
| report-Q15-8 | 0.995× | 0.994× | 0.995× | 0.993–0.997× | 1.01× | 1.22× | 0 / 0 |

### append-ahead

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q9 distinct users by region | 0.981× | 0.999× | 0.990× | 0.970–1.003× | 0.98× | 1.88× | 0 / 0 |
| Q11 distinct users by model | 1.009× | 0.983× | 0.996× | 0.989–1.001× | 1.00× | 2.29× | 0 / 0 |
| Q14 distinct users by phrase | 1.071× | 0.982× | 1.057× | 1.055–1.071× | 1.06× | 2.32× | 1 / 0 |
| report-Q9-8 | 0.999× | 0.995× | 0.995× | 0.994–0.999× | 1.01× | 1.24× | 0 / 0 |
| report-Q11-8 | 0.969× | 1.032× | 0.998× | 0.980–1.009× | 1.00× | 1.41× | 0 / 0 |
| report-Q14-8 | 1.028× | 1.007× | 1.021× | 1.015–1.025× | 1.02× | 1.70× | 0 / 0 |
| pairs-runs | 1.027× | 0.995× | 1.013× | 1.011–1.022× | 1.01× | 2.24× | 0 / 0 |
| pairs-shuffled | 1.049× | 0.982× | 1.013× | 1.008–1.031× | 0.99× | 1.33× | 0 / 0 |
| pairs-taxi | 1.024× | 0.997× | 1.002× | 0.996–1.007× | 1.00× | 0.59× | 0 / 0 |
| pairs-quantity | 0.943× | 0.925× | 0.943× | 0.900–0.956× | 0.93× | 0.98× | 0 / 0 |
| pairs-regions | 0.958× | 1.003× | 0.982× | 0.978–0.998× | 0.99× | 0.82× | 0 / 0 |
| pairs-engine | 1.003× | 0.997× | 1.002× | 0.991–1.004× | 0.99× | 1.74× | 0 / 0 |
| pairs-counter | 0.984× | 0.991× | 0.988× | 0.982–0.995× | 1.00× | 1.90× | 0 / 0 |
| pairs-refresh | 1.006× | 1.019× | 1.013× | 1.008–1.022× | 1.01× | 1.37× | 0 / 0 |
| distinct-wide | 1.053× | 1.024× | 1.035× | 1.014–1.046× | 1.00× | 1.84× | 0 / 0 |
| distinct-sparse | 1.058× | 1.023× | 1.028× | 1.014–1.033× | 1.01× | 1.12× | 0 / 0 |
| distinct-hot | 1.057× | 1.023× | 1.029× | 1.021–1.044× | 1.03× | 2.01× | 0 / 0 |
| users8 | 1.038× | 1.005× | 1.026× | 1.022–1.034× | 1.01× | 2.49× | 0 / 0 |
| distinct-one | 1.012× | 1.024× | 1.016× | 1.010–1.020× | 1.02× | 1.24× | 0 / 0 |
| report-Q15-8 | 0.987× | 1.010× | 0.991× | 0.987–0.997× | 1.00× | 1.25× | 0 / 0 |

[append48-a](append48-a.csv) · [append48-b](append48-b.csv)
