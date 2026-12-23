## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 40 measured rounds, 20 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 24 to 66 in A and 19 to 49 in B.

The 3 included queries from the expanded panel and the 20 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| active-cache | Panel cases | 0.973× | 2.18× | 0.986× | 2.12× | 0/3 |
| active-cache | Other inputs | 1.062× | 1.48× | 1.102× | 1.20× | 9/20 |
| cycle-page | Panel cases | 1.014× | 2.16× | 1.048× | 2.26× | 0/3 |
| cycle-page | Other inputs | 1.062× | 1.48× | 1.029× | 1.12× | 8/20 |
| cycle-probe | Panel cases | 0.986× | 2.17× | 1.000× | 2.15× | 0/3 |
| cycle-probe | Other inputs | 1.060× | 1.48× | 1.036× | 1.13× | 6/20 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 5-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### active-cache

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q9 distinct users by region | 1.036× | 0.994× | 1.000× | 0.997–1.028× | 1.00× | 1.98× | 2 / 2 |
| Q11 distinct users by model | 0.961× | 1.019× | 0.989× | 0.973–0.995× | 1.01× | 2.33× | 0 / 0 |
| Q14 distinct users by phrase | 0.908× | 0.997× | 0.931× | 0.909–0.951× | 0.94× | 2.23× | 0 / 2 |
| report-Q9-8 | 1.055× | 1.014× | 1.020× | 1.009–1.041× | 1.02× | 1.33× | 0 / 0 |
| report-Q11-8 | 0.975× | 1.021× | 1.006× | 0.999–1.023× | 0.98× | 1.39× | 0 / 0 |
| report-Q14-8 | 1.026× | 1.011× | 1.011× | 0.989–1.051× | 0.99× | 1.73× | 0 / 0 |
| pairs-runs | 0.980× | 0.973× | 0.980× | 0.977–0.982× | 1.00× | 2.26× | 0 / 0 |
| pairs-shuffled | 1.141× | 1.114× | 1.116× | 1.105–1.147× | 1.11× | 1.57× | 0 / 0 |
| pairs-taxi | 2.196× | 2.139× | 2.170× | 2.145–2.196× | 2.09× | 1.16× | 0 / 0 |
| pairs-quantity | 1.016× | 0.967× | 0.991× | 0.982–1.019× | 0.98× | 0.99× | 0 / 0 |
| pairs-regions | 1.211× | 1.186× | 1.189× | 1.186–1.197× | 1.18× | 0.96× | 0 / 0 |
| pairs-engine | 1.195× | 1.077× | 1.090× | 1.066–1.154× | 1.06× | 1.94× | 0 / 0 |
| pairs-counter | 1.010× | 0.895× | 0.953× | 0.931–0.989× | 0.98× | 2.08× | 0 / 0 |
| pairs-refresh | 1.223× | 1.188× | 1.211× | 1.178–1.235× | 1.22× | 1.62× | 0 / 0 |
| distinct-wide | 0.978× | 1.126× | 0.988× | 0.982–1.006× | 1.00× | 1.93× | 0 / 0 |
| distinct-sparse | 0.946× | 0.988× | 0.963× | 0.945–1.021× | 0.99× | 1.06× | 0 / 0 |
| distinct-hot | 0.980× | 0.983× | 0.983× | 0.975–0.997× | 0.99× | 1.99× | 0 / 0 |
| users8 | 0.975× | 1.031× | 0.983× | 0.971–0.999× | 0.97× | 2.59× | 0 / 0 |
| distinct-one | 0.993× | 0.954× | 0.990× | 0.981–0.992× | 1.00× | 1.21× | 0 / 0 |
| report-Q15-8 | 1.003× | 1.034× | 1.026× | 1.005–1.028× | 1.01× | 1.30× | 0 / 0 |
| degree-single | 0.972× | 0.948× | 0.970× | 0.948–0.972× | 1.00× | 1.06× | 0 / 0 |
| degree-common | 1.036× | 0.922× | 0.991× | 0.972–1.051× | 1.01× | 1.39× | 0 / 0 |
| degree-unique | 1.014× | 1.010× | 1.010× | 0.999–1.031× | 1.04× | 1.24× | 0 / 0 |

### cycle-page

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q9 distinct users by region | 1.001× | 0.969× | 0.994× | 0.972–0.998× | 0.98× | 1.89× | 2 / 1 |
| Q11 distinct users by model | 0.974× | 1.027× | 1.004× | 0.989–1.024× | 1.00× | 2.36× | 0 / 0 |
| Q14 distinct users by phrase | 0.950× | 1.109× | 1.044× | 1.016–1.071× | 1.05× | 2.26× | 0 / 1 |
| report-Q9-8 | 1.001× | 1.066× | 1.040× | 0.997–1.063× | 1.03× | 1.32× | 0 / 0 |
| report-Q11-8 | 0.989× | 0.976× | 0.976× | 0.970–1.008× | 1.01× | 1.41× | 0 / 0 |
| report-Q14-8 | 1.064× | 0.960× | 1.034× | 0.997–1.062× | 1.00× | 1.73× | 0 / 0 |
| pairs-runs | 1.001× | 1.001× | 1.001× | 0.994–1.008× | 1.02× | 2.29× | 0 / 0 |
| pairs-shuffled | 1.199× | 1.113× | 1.146× | 1.118–1.165× | 1.14× | 1.57× | 0 / 0 |
| pairs-taxi | 2.122× | 2.204× | 2.141× | 2.101–2.215× | 2.05× | 1.14× | 0 / 0 |
| pairs-quantity | 0.919× | 0.875× | 0.889× | 0.867–0.910× | 0.89× | 0.92× | 0 / 0 |
| pairs-regions | 1.215× | 1.142× | 1.177× | 1.170–1.200× | 1.20× | 0.96× | 0 / 0 |
| pairs-engine | 1.105× | 1.086× | 1.086× | 1.071–1.138× | 1.09× | 1.88× | 0 / 0 |
| pairs-counter | 1.039× | 1.085× | 1.044× | 1.039–1.062× | 1.06× | 2.21× | 0 / 0 |
| pairs-refresh | 1.310× | 1.218× | 1.261× | 1.236–1.290× | 1.24× | 1.70× | 0 / 0 |
| distinct-wide | 0.920× | 1.178× | 1.008× | 0.982–1.020× | 0.99× | 1.93× | 0 / 0 |
| distinct-sparse | 0.997× | 0.983× | 0.983× | 0.970–1.002× | 1.00× | 1.08× | 0 / 0 |
| distinct-hot | 1.016× | 0.932× | 0.988× | 0.948–1.002× | 0.96× | 1.90× | 0 / 0 |
| users8 | 0.964× | 1.000× | 0.972× | 0.971–0.974× | 0.98× | 2.60× | 0 / 0 |
| distinct-one | 1.025× | 0.954× | 1.001× | 0.992–1.012× | 1.01× | 1.25× | 0 / 0 |
| report-Q15-8 | 0.963× | 0.976× | 0.963× | 0.953–0.993× | 0.96× | 1.32× | 0 / 0 |
| degree-single | 1.000× | 0.989× | 0.998× | 0.965–1.018× | 0.95× | 1.06× | 0 / 0 |
| degree-common | 0.922× | 0.930× | 0.930× | 0.917–0.943× | 0.93× | 1.31× | 0 / 0 |
| degree-unique | 0.998× | 1.025× | 1.013× | 1.006–1.025× | 1.05× | 1.26× | 0 / 0 |

### cycle-probe

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q9 distinct users by region | 0.930× | 1.017× | 0.979× | 0.943–1.011× | 0.97× | 1.94× | 2 / 1 |
| Q11 distinct users by model | 0.970× | 1.008× | 0.998× | 0.985–1.006× | 1.00× | 2.39× | 0 / 0 |
| Q14 distinct users by phrase | 0.925× | 0.995× | 0.981× | 0.937–0.984× | 0.98× | 2.21× | 0 / 1 |
| report-Q9-8 | 1.023× | 1.022× | 1.023× | 1.019–1.042× | 1.03× | 1.29× | 0 / 0 |
| report-Q11-8 | 0.983× | 0.931× | 0.965× | 0.940–0.983× | 0.99× | 1.37× | 0 / 0 |
| report-Q14-8 | 1.069× | 1.000× | 1.026× | 1.012–1.069× | 1.01× | 1.75× | 0 / 0 |
| pairs-runs | 0.996× | 1.003× | 0.999× | 0.990–1.008× | 1.00× | 2.25× | 0 / 0 |
| pairs-shuffled | 1.055× | 1.073× | 1.067× | 1.050–1.073× | 1.08× | 1.46× | 0 / 0 |
| pairs-taxi | 2.191× | 2.072× | 2.084× | 2.067–2.090× | 2.03× | 1.17× | 0 / 0 |
| pairs-quantity | 0.958× | 0.876× | 0.948× | 0.938–0.964× | 0.94× | 0.93× | 0 / 0 |
| pairs-regions | 1.220× | 1.188× | 1.202× | 1.194–1.213× | 1.21× | 0.98× | 0 / 0 |
| pairs-engine | 1.144× | 1.053× | 1.056× | 1.053–1.116× | 1.07× | 1.86× | 0 / 0 |
| pairs-counter | 0.970× | 0.945× | 0.959× | 0.923–0.971× | 1.00× | 2.08× | 0 / 0 |
| pairs-refresh | 1.249× | 1.234× | 1.245× | 1.228–1.251× | 1.21× | 1.71× | 0 / 0 |
| distinct-wide | 0.955× | 1.101× | 0.989× | 0.970–1.039× | 1.00× | 1.93× | 0 / 0 |
| distinct-sparse | 0.962× | 1.047× | 1.009× | 0.945–1.040× | 0.99× | 1.13× | 0 / 0 |
| distinct-hot | 1.008× | 0.965× | 0.994× | 0.970–1.002× | 0.97× | 1.91× | 0 / 0 |
| users8 | 0.982× | 1.061× | 1.015× | 1.012–1.023× | 1.00× | 2.69× | 0 / 0 |
| distinct-one | 1.043× | 0.989× | 1.023× | 1.019–1.043× | 1.03× | 1.26× | 0 / 0 |
| report-Q15-8 | 1.010× | 0.970× | 0.998× | 0.981–1.016× | 0.98× | 1.36× | 0 / 0 |
| degree-single | 0.919× | 0.972× | 0.965× | 0.961–0.968× | 0.97× | 1.04× | 0 / 0 |
| degree-common | 1.035× | 0.937× | 0.999× | 0.969–1.029× | 1.04× | 1.43× | 0 / 0 |
| degree-unique | 1.015× | 0.982× | 0.998× | 0.979–1.013× | 1.00× | 1.27× | 0 / 0 |

[cycle48-a](cycle48-a.csv) · [cycle48-b](cycle48-b.csv)
