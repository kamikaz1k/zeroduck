## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 24 measured rounds, 12 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 12 to 14 in A and 10 to 13 in B.

The 4 included queries from the expanded panel and the 16 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| first-measure | Panel cases | 1.014× | 2.18× | 1.057× | 2.28× | 1/4 |
| first-measure | Other inputs | 1.002× | 1.15× | 1.009× | 1.04× | 6/16 |
| first-check | Panel cases | 0.988× | 2.14× | 1.007× | 2.17× | 0/4 |
| first-check | Other inputs | 1.031× | 1.17× | 1.019× | 1.05× | 8/16 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 4-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### first-measure

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q14 distinct users by phrase | 1.059× | 1.118× | 1.102× | 1.084–1.109× | 1.08× | 2.29× | 6 / 6 |
| Q11 distinct users by model | 1.019× | 0.984× | 0.990× | 0.985–0.997× | 0.99× | 2.33× | 0 / 0 |
| Q9 distinct users by region | 0.998× | 0.966× | 0.970× | 0.969–1.021× | 1.00× | 1.94× | 0 / 0 |
| report-Q14-8 | 1.052× | 1.055× | 1.054× | 1.052–1.062× | 1.06× | 1.78× | 0 / 0 |
| report-Q11-8 | 0.976× | 1.005× | 0.993× | 0.976–1.014× | 1.01× | 1.42× | 0 / 0 |
| report-Q9-8 | 0.975× | 0.981× | 0.981× | 0.974–0.984× | 0.98× | 1.22× | 0 / 0 |
| degree-single | 1.211× | 1.154× | 1.160× | 1.154–1.173× | 1.17× | 1.17× | 0 / 0 |
| degree-paired | 0.987× | 1.014× | 1.006× | 0.995–1.014× | 0.97× | 0.98× | 0 / 0 |
| degree-unique | 0.980× | 1.007× | 1.002× | 0.980–1.022× | 0.98× | 1.12× | 0 / 0 |
| degree-common | 0.883× | 0.901× | 0.897× | 0.881–0.903× | 0.90× | 1.21× | 0 / 0 |
| distinct-one | 1.020× | 1.045× | 1.032× | 1.020–1.034× | 1.04× | 1.23× | 0 / 0 |
| distinct-sparse | 1.016× | 1.003× | 1.014× | 1.011–1.016× | 1.00× | 1.10× | 0 / 0 |
| distinct-hot | 0.939× | 0.941× | 0.939× | 0.928–0.953× | 0.91× | 1.85× | 0 / 0 |
| distinct-wide | 1.015× | 1.066× | 1.047× | 1.015–1.066× | 0.97× | 1.78× | 0 / 0 |
| pairs-taxi | 1.024× | 0.932× | 0.940× | 0.925–0.988× | 0.95× | 0.58× | 0 / 0 |
| pairs-shuffled | 1.012× | 1.024× | 1.015× | 0.998–1.022× | 1.01× | 1.34× | 0 / 0 |
| mix-high | 1.013× | 0.953× | 0.999× | 0.980–1.033× | 0.99× | 0.67× | 0 / 0 |
| mix-low | 0.986× | 1.019× | 0.991× | 0.984–1.004× | 0.98× | 0.72× | 0 / 0 |
| report-Q15-8 | 0.994× | 0.983× | 0.985× | 0.982–0.998× | 0.99× | 1.21× | 0 / 0 |
| Q37 URL ranking | 1.009× | 0.985× | 1.000× | 0.985–1.014× | 0.98× | 2.19× | 0 / 0 |

### first-check

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q14 distinct users by phrase | 0.992× | 1.086× | 1.004× | 0.984–1.017× | 0.98× | 2.17× | 6 / 8 |
| Q11 distinct users by model | 1.022× | 0.976× | 0.995× | 0.984–1.008× | 0.98× | 2.28× | 0 / 0 |
| Q9 distinct users by region | 1.008× | 0.959× | 0.981× | 0.969–1.008× | 1.01× | 1.90× | 0 / 0 |
| report-Q14-8 | 1.037× | 1.060× | 1.045× | 1.036–1.059× | 1.06× | 1.76× | 0 / 0 |
| report-Q11-8 | 1.018× | 0.959× | 0.996× | 0.959–1.013× | 0.98× | 1.44× | 0 / 0 |
| report-Q9-8 | 0.991× | 1.001× | 1.000× | 0.981–1.008× | 0.99× | 1.22× | 0 / 0 |
| degree-single | 1.207× | 1.171× | 1.201× | 1.175–1.207× | 1.18× | 1.15× | 0 / 0 |
| degree-paired | 1.075× | 0.999× | 1.018× | 0.999–1.051× | 1.00× | 0.97× | 0 / 0 |
| degree-unique | 1.061× | 1.084× | 1.084× | 1.030–1.102× | 1.04× | 1.19× | 0 / 0 |
| degree-common | 1.057× | 1.070× | 1.057× | 1.050–1.088× | 1.07× | 1.43× | 0 / 0 |
| distinct-one | 1.046× | 1.068× | 1.054× | 1.045–1.061× | 1.06× | 1.26× | 0 / 0 |
| distinct-sparse | 1.020× | 1.022× | 1.020× | 1.008–1.034× | 1.00× | 1.11× | 0 / 0 |
| distinct-hot | 0.943× | 0.965× | 0.964× | 0.953–0.969× | 0.97× | 1.86× | 0 / 0 |
| distinct-wide | 0.880× | 1.099× | 1.045× | 0.958–1.089× | 1.00× | 1.68× | 0 / 0 |
| pairs-taxi | 1.030× | 0.965× | 0.996× | 0.988–1.023× | 0.99× | 0.58× | 0 / 0 |
| pairs-shuffled | 1.015× | 1.011× | 1.011× | 1.006–1.032× | 1.01× | 1.35× | 0 / 0 |
| mix-high | 1.025× | 1.032× | 1.032× | 1.021–1.037× | 1.01× | 0.69× | 0 / 0 |
| mix-low | 0.994× | 0.989× | 0.992× | 0.983–1.000× | 0.97× | 0.73× | 0 / 0 |
| report-Q15-8 | 1.003× | 0.997× | 1.002× | 0.993–1.007× | 1.00× | 1.24× | 0 / 0 |
| Q37 URL ranking | 0.986× | 0.966× | 0.973× | 0.966–0.982× | 0.99× | 2.24× | 0 / 0 |

[first48-a](first48-a.csv) · [first48-b](first48-b.csv)
