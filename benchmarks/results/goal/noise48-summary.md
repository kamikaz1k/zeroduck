## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 48 measured rounds, 24 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 10 to 17 in A and 11 to 22 in B.

The 8 included queries from the expanded panel and the 4 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| control-copy | Panel cases | 1.004× | 1.93× | 1.001× | 1.84× | 3/8 |
| control-copy | Other inputs | 1.004× | 1.01× | 1.009× | 1.29× | 2/4 |
| stream-direct | Panel cases | 1.017× | 1.96× | 1.019× | 1.87× | 3/8 |
| stream-direct | Other inputs | 1.021× | 1.03× | 1.037× | 1.33× | 3/4 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 4-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### control-copy

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q14 distinct users by phrase | 0.997× | 1.023× | 1.005× | 0.991–1.009× | 1.00× | 2.11× | 4 / 5 |
| Q15 engine and phrase ranking | 0.977× | 1.037× | 1.009× | 0.998–1.020× | 1.01× | 1.61× | 0 / 0 |
| Q6 distinct phrases | 1.009× | 0.977× | 0.988× | 0.979–1.009× | 1.00× | 1.52× | 0 / 0 |
| Q13 phrase ranking | 1.016× | 1.019× | 1.018× | 1.016–1.024× | 1.02× | 1.52× | 0 / 0 |
| Q9 distinct users by region | 0.999× | 1.032× | 1.005× | 1.003–1.012× | 1.01× | 1.88× | 0 / 0 |
| Q11 distinct users by model | 1.007× | 1.008× | 1.008× | 1.001–1.011× | 1.00× | 2.36× | 0 / 0 |
| report-Q14-8 | 1.015× | 1.012× | 1.015× | 1.011–1.019× | 1.01× | 1.64× | 0 / 0 |
| report-Q15-8 | 1.020× | 0.986× | 0.997× | 0.994–1.004× | 1.00× | 1.19× | 0 / 0 |
| mix-long | 1.016× | 1.001× | 1.009× | 1.005–1.016× | 1.02× | 1.02× | 0 / 0 |
| mix-dense | 0.997× | 1.003× | 0.998× | 0.996–1.003× | 1.01× | 0.52× | 0 / 0 |
| Q37 URL ranking | 1.006× | 1.011× | 1.011× | 0.997–1.013× | 1.01× | 2.13× | 0 / 0 |
| Q38 Title ranking | 0.987× | 0.971× | 0.984× | 0.971–0.985× | 0.98× | 2.57× | 0 / 0 |

### stream-direct

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q14 distinct users by phrase | 1.075× | 1.079× | 1.075× | 1.073–1.082× | 1.07× | 2.26× | 4 / 4 |
| Q15 engine and phrase ranking | 1.071× | 1.053× | 1.066× | 1.046–1.073× | 1.06× | 1.69× | 0 / 0 |
| Q6 distinct phrases | 1.010× | 0.968× | 1.001× | 0.986–1.003× | 1.00× | 1.56× | 0 / 0 |
| Q13 phrase ranking | 1.011× | 1.023× | 1.015× | 1.009–1.018× | 1.01× | 1.50× | 0 / 0 |
| Q9 distinct users by region | 0.983× | 1.031× | 1.001× | 0.992–1.005× | 0.99× | 1.89× | 0 / 0 |
| Q11 distinct users by model | 0.997× | 1.001× | 1.001× | 0.997–1.001× | 1.00× | 2.37× | 0 / 0 |
| report-Q14-8 | 1.037× | 1.036× | 1.037× | 1.033–1.037× | 1.05× | 1.68× | 0 / 0 |
| report-Q15-8 | 1.049× | 1.046× | 1.047× | 1.042–1.051× | 1.06× | 1.25× | 0 / 0 |
| mix-long | 1.015× | 1.000× | 1.011× | 1.006–1.015× | 1.02× | 1.00× | 0 / 0 |
| mix-dense | 1.002× | 0.984× | 0.992× | 0.988–0.999× | 0.99× | 0.53× | 0 / 0 |
| Q37 URL ranking | 0.992× | 0.989× | 0.990× | 0.987–0.995× | 1.00× | 2.10× | 0 / 0 |
| Q38 Title ranking | 1.006× | 0.986× | 0.990× | 0.984–1.000× | 0.99× | 2.64× | 0 / 0 |

[noise48-a](noise48-a.csv) · [noise48-b](noise48-b.csv)
