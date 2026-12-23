## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 24 measured rounds, 12 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 14 to 17 in A and 16 to 26 in B.

The 3 included queries from the expanded panel and the 11 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| pair-raw | Panel cases | 0.979× | 2.26× | 0.990× | 2.21× | 1/3 |
| pair-raw | Other inputs | 0.999× | 1.41× | 0.992× | 1.00× | 4/11 |
| pair-span | Panel cases | 1.019× | 2.24× | 1.012× | 2.26× | 1/3 |
| pair-span | Other inputs | 1.017× | 1.44× | 1.033× | 1.04× | 5/11 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 4-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### pair-raw

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q9 distinct users by region | 0.958× | 0.967× | 0.967× | 0.932–1.004× | 0.96× | 1.91× | 0 / 0 |
| Q14 distinct users by phrase | 0.865× | 1.027× | 0.962× | 0.952–0.997× | 0.97× | 2.27× | 0 / 0 |
| Q11 distinct users by model | 1.024× | 1.009× | 1.009× | 0.999–1.050× | 1.03× | 2.66× | 0 / 0 |
| report-Q9-8 | 1.002× | 0.975× | 0.997× | 0.996–0.999× | 1.02× | 1.26× | 0 / 0 |
| report-Q14-8 | 1.003× | 1.004× | 1.003× | 0.998–1.009× | 1.00× | 1.69× | 0 / 0 |
| report-Q11-8 | 1.003× | 1.067× | 1.048× | 1.033–1.057× | 1.00× | 1.48× | 0 / 0 |
| pairs-runs | 0.974× | 1.024× | 1.012× | 0.992–1.021× | 0.99× | 2.13× | 0 / 0 |
| pairs-shuffled | 1.043× | 1.009× | 1.019× | 1.011–1.023× | 1.00× | 1.38× | 0 / 0 |
| pairs-counter | 0.965× | 1.014× | 0.982× | 0.972–1.002× | 1.02× | 2.09× | 0 / 0 |
| pairs-refresh | 0.993× | 0.986× | 0.987× | 0.978–1.001× | 1.00× | 1.33× | 0 / 0 |
| pairs-taxi | 0.987× | 1.024× | 1.011× | 0.992–1.020× | 1.03× | 0.58× | 0 / 0 |
| pairs-quantity | 0.935× | 0.957× | 0.940× | 0.935–0.947× | 0.93× | 0.89× | 0 / 0 |
| distinct-wide | 0.937× | 0.959× | 0.940× | 0.896–0.962× | 0.96× | 1.67× | 0 / 0 |
| distinct-hot | 1.121× | 1.025× | 1.056× | 0.994–1.121× | 1.06× | 2.05× | 0 / 0 |

### pair-span

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q9 distinct users by region | 1.070× | 0.929× | 0.958× | 0.944–1.014× | 0.98× | 1.91× | 0 / 0 |
| Q14 distinct users by phrase | 0.987× | 1.077× | 1.064× | 1.053–1.080× | 1.06× | 2.36× | 0 / 0 |
| Q11 distinct users by model | 1.047× | 1.038× | 1.038× | 1.031–1.045× | 1.00× | 2.49× | 0 / 0 |
| report-Q9-8 | 0.999× | 1.004× | 1.004× | 1.001–1.008× | 1.02× | 1.32× | 0 / 0 |
| report-Q14-8 | 0.960× | 1.010× | 0.995× | 0.980–0.998× | 1.00× | 1.63× | 0 / 0 |
| report-Q11-8 | 1.020× | 1.066× | 1.054× | 1.031–1.063× | 1.02× | 1.47× | 0 / 0 |
| pairs-runs | 0.991× | 0.986× | 0.988× | 0.986–0.989× | 0.99× | 2.13× | 0 / 0 |
| pairs-shuffled | 1.028× | 1.001× | 1.012× | 1.009–1.016× | 1.01× | 1.38× | 0 / 0 |
| pairs-counter | 0.969× | 0.996× | 0.989× | 0.977–0.996× | 0.99× | 1.91× | 0 / 0 |
| pairs-refresh | 0.993× | 1.043× | 1.007× | 0.987–1.045× | 1.02× | 1.40× | 0 / 0 |
| pairs-taxi | 1.087× | 1.060× | 1.077× | 1.060–1.087× | 1.07× | 0.59× | 0 / 0 |
| pairs-quantity | 1.028× | 1.079× | 1.066× | 1.031–1.079× | 1.07× | 1.01× | 0 / 0 |
| distinct-wide | 0.909× | 1.070× | 0.986× | 0.959–1.012× | 1.01× | 1.87× | 0 / 0 |
| distinct-hot | 1.067× | 1.003× | 1.016× | 1.003–1.060× | 1.01× | 2.04× | 0 / 0 |

[span48-a](span48-a.csv) · [span48-b](span48-b.csv)
