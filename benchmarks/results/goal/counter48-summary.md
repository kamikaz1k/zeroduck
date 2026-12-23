## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 40 measured rounds, 20 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 18 to 62 in A and 37 to 125 in B.

The 8 included queries from the expanded panel and the 16 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| counter-wide | Panel cases | 1.008× | 1.96× | 0.996× | 1.93× | 2/8 |
| counter-wide | Other inputs | 0.981× | 0.94× | 0.983× | 0.90× | 3/16 |
| counter-half | Panel cases | 1.007× | 2.00× | 1.008× | 1.95× | 2/8 |
| counter-half | Other inputs | 0.989× | 0.95× | 1.002× | 0.92× | 3/16 |
| counter-two | Panel cases | 1.011× | 2.03× | 1.038× | 2.01× | 2/8 |
| counter-two | Other inputs | 1.001× | 0.96× | 0.959× | 0.88× | 4/16 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 5-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### counter-wide

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q15 engine and phrase ranking | 0.906× | 0.982× | 0.942× | 0.900–0.968× | 0.93× | 1.37× | 0 / 0 |
| report-Q15-8 | 0.984× | 0.978× | 0.978× | 0.975–0.983× | 0.98× | 1.22× | 0 / 0 |
| mix-high | 0.878× | 0.954× | 0.928× | 0.915–0.939× | 0.89× | 0.66× | 0 / 0 |
| mix-dense | 1.068× | 1.029× | 1.044× | 1.030–1.067× | 1.05× | 0.58× | 0 / 0 |
| mix-low | 0.963× | 1.055× | 0.996× | 0.965–1.003× | 0.97× | 0.65× | 0 / 0 |
| mix-long | 0.970× | 0.974× | 0.974× | 0.964–0.977× | 0.99× | 0.99× | 0 / 0 |
| mix-many | 0.998× | 0.997× | 0.997× | 0.984–1.011× | 1.00× | 0.67× | 0 / 0 |
| mix-both | 1.019× | 1.011× | 1.019× | 1.015–1.023× | 1.01× | 0.66× | 0 / 0 |
| composite-one | 0.955× | 0.936× | 0.944× | 0.941–0.954× | 0.95× | 0.99× | 0 / 0 |
| composite-sparse | 0.960× | 0.961× | 0.960× | 0.950–0.972× | 1.00× | 1.11× | 0 / 0 |
| composite-wide | 0.928× | 0.974× | 0.959× | 0.949–0.966× | 0.92× | 0.65× | 0 / 0 |
| composite-hot | 1.048× | 1.128× | 1.083× | 1.068–1.112× | 1.10× | 1.27× | 0 / 0 |
| Q6 distinct phrases | 1.020× | 0.983× | 1.001× | 0.988–1.028× | 1.02× | 1.56× | 0 / 0 |
| Q13 phrase ranking | 1.029× | 0.985× | 1.004× | 0.996–1.029× | 1.03× | 1.56× | 0 / 0 |
| Q14 distinct users by phrase | 0.920× | 1.030× | 0.982× | 0.944–1.023× | 1.00× | 2.47× | 0 / 1 |
| Q11 distinct users by model | 1.001× | 0.997× | 1.001× | 0.992–1.003× | 1.04× | 2.40× | 0 / 0 |
| Q9 distinct users by region | 0.976× | 1.168× | 1.106× | 1.043–1.130× | 1.11× | 2.03× | 0 / 0 |
| Q37 URL ranking | 1.015× | 1.033× | 1.022× | 1.011–1.026× | 1.03× | 2.11× | 0 / 0 |
| Q38 Title ranking | 1.014× | 1.001× | 1.014× | 1.001–1.028× | 1.02× | 2.62× | 0 / 0 |
| self-many-group | 0.994× | 0.934× | 0.979× | 0.969–0.991× | 0.98× | 0.91× | 0 / 0 |
| exact-URL-8 | 0.871× | 0.869× | 0.869× | 0.864–0.874× | 0.87× | 1.27× | 0 / 0 |
| distinct-hot | 0.980× | 1.115× | 1.009× | 0.994–1.018× | 1.03× | 2.00× | 0 / 0 |
| pairs-runs | 0.962× | 1.007× | 0.980× | 0.959–0.996× | 1.00× | 2.23× | 0 / 0 |
| pairs-taxi | 0.973× | 1.043× | 0.995× | 0.986–1.082× | 1.01× | 0.57× | 0 / 0 |

### counter-half

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q15 engine and phrase ranking | 1.012× | 1.003× | 1.012× | 0.980–1.027× | 1.00× | 1.63× | 0 / 1 |
| report-Q15-8 | 0.996× | 0.962× | 0.979× | 0.975–0.994× | 0.99× | 1.23× | 0 / 0 |
| mix-high | 0.977× | 0.923× | 0.961× | 0.935–0.970× | 0.94× | 0.71× | 0 / 0 |
| mix-dense | 0.958× | 0.979× | 0.967× | 0.967–0.968× | 0.98× | 0.53× | 0 / 0 |
| mix-low | 1.039× | 1.137× | 1.078× | 1.060–1.092× | 1.09× | 0.67× | 0 / 0 |
| mix-long | 1.005× | 0.995× | 1.005× | 0.998–1.013× | 1.02× | 1.02× | 0 / 0 |
| mix-many | 0.992× | 0.953× | 0.973× | 0.962–0.994× | 1.01× | 0.69× | 0 / 0 |
| mix-both | 0.971× | 1.010× | 0.977× | 0.969–0.980× | 0.96× | 0.63× | 0 / 0 |
| composite-one | 0.957× | 0.987× | 0.967× | 0.960–0.980× | 0.98× | 0.99× | 0 / 0 |
| composite-sparse | 1.006× | 0.985× | 0.991× | 0.985–1.015× | 0.98× | 1.12× | 0 / 0 |
| composite-wide | 0.997× | 1.035× | 1.016× | 0.983–1.023× | 1.01× | 0.70× | 0 / 0 |
| composite-hot | 1.051× | 1.045× | 1.048× | 1.039–1.057× | 1.08× | 1.28× | 0 / 0 |
| Q6 distinct phrases | 1.005× | 0.939× | 1.002× | 0.976–1.006× | 1.00× | 1.57× | 0 / 0 |
| Q13 phrase ranking | 1.024× | 0.970× | 0.995× | 0.988–1.003× | 1.01× | 1.54× | 0 / 0 |
| Q14 distinct users by phrase | 0.835× | 0.918× | 0.916× | 0.847–0.943× | 0.90× | 2.39× | 0 / 1 |
| Q11 distinct users by model | 0.993× | 0.994× | 0.994× | 0.960–1.014× | 1.01× | 2.43× | 0 / 0 |
| Q9 distinct users by region | 1.127× | 1.157× | 1.157× | 1.079–1.185× | 1.14× | 1.99× | 0 / 0 |
| Q37 URL ranking | 0.967× | 1.044× | 1.002× | 0.990–1.027× | 0.99× | 2.14× | 0 / 0 |
| Q38 Title ranking | 1.019× | 0.955× | 0.989× | 0.980–1.005× | 0.98× | 2.65× | 0 / 0 |
| self-many-group | 1.024× | 1.024× | 1.024× | 1.012–1.027× | 1.01× | 0.94× | 0 / 0 |
| exact-URL-8 | 0.948× | 0.922× | 0.922× | 0.909–0.939× | 0.94× | 1.36× | 0 / 0 |
| distinct-hot | 0.960× | 1.040× | 0.985× | 0.966–0.990× | 0.98× | 1.98× | 0 / 0 |
| pairs-runs | 0.992× | 1.019× | 0.999× | 0.985–1.002× | 1.00× | 2.21× | 0 / 0 |
| pairs-taxi | 1.025× | 0.870× | 0.948× | 0.926–0.976× | 0.94× | 0.57× | 0 / 0 |

### counter-two

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q15 engine and phrase ranking | 0.987× | 1.053× | 0.995× | 0.991–1.001× | 1.00× | 1.54× | 0 / 0 |
| report-Q15-8 | 0.984× | 1.000× | 0.989× | 0.983–0.992× | 0.98× | 1.24× | 0 / 0 |
| mix-high | 0.901× | 0.941× | 0.931× | 0.909–0.938× | 0.89× | 0.70× | 0 / 0 |
| mix-dense | 1.016× | 1.052× | 1.037× | 1.033–1.038× | 1.04× | 0.55× | 0 / 0 |
| mix-low | 1.008× | 0.878× | 0.996× | 0.972–1.008× | 0.99× | 0.62× | 0 / 0 |
| mix-long | 1.030× | 1.023× | 1.025× | 1.021–1.033× | 1.03× | 1.01× | 0 / 0 |
| mix-many | 0.994× | 1.090× | 1.004× | 1.000–1.039× | 1.01× | 0.72× | 0 / 0 |
| mix-both | 1.038× | 1.128× | 1.076× | 1.033–1.117× | 1.06× | 0.71× | 0 / 0 |
| composite-one | 0.980× | 0.944× | 0.956× | 0.940–0.963× | 0.97× | 0.98× | 0 / 0 |
| composite-sparse | 0.980× | 0.984× | 0.984× | 0.971–0.989× | 0.99× | 1.12× | 0 / 0 |
| composite-wide | 0.995× | 1.028× | 1.007× | 0.992–1.015× | 1.01× | 0.70× | 0 / 0 |
| composite-hot | 1.071× | 1.127× | 1.079× | 1.065–1.113× | 1.10× | 1.32× | 0 / 0 |
| Q6 distinct phrases | 1.015× | 0.991× | 1.000× | 0.990–1.024× | 1.00× | 1.57× | 0 / 0 |
| Q13 phrase ranking | 0.966× | 0.983× | 0.979× | 0.975–0.986× | 0.98× | 1.60× | 0 / 0 |
| Q14 distinct users by phrase | 0.964× | 1.054× | 1.009× | 0.976–1.024× | 1.00× | 2.56× | 0 / 1 |
| Q11 distinct users by model | 0.958× | 0.984× | 0.969× | 0.952–0.986× | 0.96× | 2.37× | 0 / 0 |
| Q9 distinct users by region | 1.114× | 1.150× | 1.144× | 1.070–1.242× | 1.12× | 2.12× | 0 / 0 |
| Q37 URL ranking | 1.018× | 0.987× | 0.995× | 0.986–1.019× | 0.98× | 2.12× | 0 / 0 |
| Q38 Title ranking | 1.019× | 1.009× | 1.009× | 1.005–1.032× | 1.01× | 2.70× | 0 / 0 |
| self-many-group | 0.998× | 1.055× | 1.020× | 1.005–1.043× | 1.04× | 0.95× | 0 / 0 |
| exact-URL-8 | 0.955× | 0.936× | 0.937× | 0.933–0.975× | 0.93× | 1.41× | 0 / 0 |
| distinct-hot | 0.992× | 1.078× | 1.017× | 1.017–1.053× | 1.01× | 2.04× | 0 / 0 |
| pairs-runs | 0.961× | 1.063× | 1.033× | 1.026–1.047× | 1.00× | 2.33× | 0 / 0 |
| pairs-taxi | 0.927× | 0.971× | 0.941× | 0.902–0.954× | 0.95× | 0.53× | 0 / 0 |

[counter48-a](counter48-a.csv) · [counter48-b](counter48-b.csv)
