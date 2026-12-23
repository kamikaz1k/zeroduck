## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 24 measured rounds, 12 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 19 to 50 in A and 18 to 34 in B.

The 5 included queries from the expanded panel and the 23 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| stream-direct | Panel cases | 0.991× | 1.81× | 0.929× | 1.79× | 1/5 |
| stream-direct | Other inputs | 1.008× | 1.07× | 1.024× | 1.27× | 7/23 |
| stream-runs | Panel cases | 0.980× | 1.80× | 0.976× | 1.88× | 0/5 |
| stream-runs | Other inputs | 0.990× | 1.06× | 0.986× | 1.23× | 4/23 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 4-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### stream-direct

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q14 distinct users by phrase | 1.129× | 1.132× | 1.132× | 1.069–1.190× | 1.11× | 2.31× | 4 / 5 |
| Q15 engine and phrase ranking | 0.991× | 1.012× | 0.999× | 0.981–1.013× | 1.02× | 1.61× | 1 / 0 |
| Q6 distinct phrases | 0.936× | 0.947× | 0.936× | 0.868–1.017× | 0.95× | 1.60× | 0 / 0 |
| Q13 phrase ranking | 0.804× | 1.065× | 0.982× | 0.915–1.005× | 0.94× | 1.44× | 2 / 1 |
| Q11 distinct users by model | 0.980× | 0.914× | 0.919× | 0.914–0.989× | 0.95× | 2.28× | 0 / 0 |
| report-Q14-8 | 0.985× | 1.070× | 1.058× | 1.025–1.060× | 1.06× | 1.87× | 0 / 0 |
| report-Q15-8 | 1.074× | 0.978× | 1.037× | 1.021–1.050× | 1.05× | 1.25× | 0 / 0 |
| mix-high | 1.008× | 1.011× | 1.011× | 0.995–1.018× | 1.01× | 0.71× | 0 / 0 |
| mix-dense | 0.953× | 0.933× | 0.933× | 0.877–0.974× | 0.95× | 0.50× | 0 / 0 |
| mix-low | 1.001× | 1.106× | 1.015× | 1.001–1.078× | 1.05× | 0.67× | 0 / 0 |
| mix-long | 0.993× | 1.008× | 1.008× | 0.998–1.029× | 1.01× | 0.99× | 0 / 0 |
| mix-many | 1.008× | 0.997× | 0.997× | 0.992–1.008× | 1.01× | 0.65× | 0 / 0 |
| mix-both | 1.026× | 1.009× | 1.026× | 1.011–1.030× | 1.02× | 0.65× | 0 / 0 |
| composite-sparse | 0.894× | 0.955× | 0.902× | 0.867–1.007× | 0.92× | 1.03× | 0 / 0 |
| composite-one | 1.042× | 0.910× | 0.970× | 0.912–1.039× | 0.98× | 0.95× | 0 / 0 |
| composite-hot | 0.979× | 1.003× | 0.992× | 0.982–1.010× | 1.00× | 1.19× | 0 / 0 |
| composite-wide | 1.252× | 1.010× | 1.163× | 1.010–1.216× | 1.16× | 0.75× | 0 / 0 |
| distinct-one | 1.015× | 0.967× | 1.005× | 0.980–1.015× | 1.02× | 1.28× | 0 / 0 |
| distinct-wide | 0.725× | 1.133× | 1.080× | 1.022–1.099× | 1.05× | 2.02× | 0 / 0 |
| distinct-hot | 0.987× | 0.988× | 0.988× | 0.980–0.993× | 0.98× | 1.94× | 0 / 0 |
| distinct-sparse | 0.953× | 0.936× | 0.938× | 0.926–0.958× | 0.95× | 1.08× | 0 / 0 |
| self-many-exact | 0.886× | 1.026× | 0.963× | 0.915–1.007× | 0.93× | 1.18× | 0 / 0 |
| self-many-group | 1.000× | 1.142× | 1.059× | 0.981–1.082× | 1.03× | 0.94× | 0 / 0 |
| self-hot-group | 0.965× | 0.979× | 0.965× | 0.960–0.989× | 1.00× | 1.40× | 0 / 0 |
| self-spread-group | 0.995× | 1.033× | 1.005× | 0.995–1.033× | 1.03× | 1.41× | 0 / 0 |
| exact-URL-8 | 1.030× | 1.093× | 1.033× | 1.021–1.093× | 1.01× | 1.34× | 0 / 0 |
| exact-Title-8 | 0.949× | 1.066× | 1.056× | 1.006–1.062× | 1.00× | 1.43× | 0 / 0 |
| short-collisions-exact | 1.011× | 1.026× | 1.022× | 1.006–1.029× | 1.01× | 0.96× | 0 / 0 |

### stream-runs

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q14 distinct users by phrase | 0.978× | 1.039× | 1.005× | 0.984–1.043× | 1.04× | 2.27× | 4 / 5 |
| Q15 engine and phrase ranking | 1.075× | 0.990× | 1.043× | 0.919–1.060× | 1.03× | 1.57× | 1 / 0 |
| Q6 distinct phrases | 0.900× | 1.004× | 0.967× | 0.944–0.986× | 0.96× | 1.53× | 0 / 0 |
| Q13 phrase ranking | 0.784× | 1.088× | 0.929× | 0.799–0.957× | 0.93× | 1.42× | 2 / 0 |
| Q11 distinct users by model | 1.002× | 0.907× | 0.958× | 0.917–1.002× | 0.95× | 2.43× | 0 / 0 |
| report-Q14-8 | 1.056× | 1.028× | 1.030× | 1.015–1.067× | 1.05× | 1.86× | 0 / 0 |
| report-Q15-8 | 1.081× | 1.032× | 1.035× | 1.032–1.040× | 1.07× | 1.28× | 0 / 0 |
| mix-high | 1.114× | 1.004× | 1.053× | 1.004–1.114× | 1.04× | 0.69× | 0 / 0 |
| mix-dense | 0.914× | 0.984× | 0.955× | 0.937–0.972× | 0.98× | 0.52× | 0 / 0 |
| mix-low | 1.020× | 0.943× | 1.016× | 0.981–1.074× | 1.00× | 0.69× | 0 / 0 |
| mix-long | 1.087× | 0.910× | 0.982× | 0.957–1.032× | 0.98× | 0.96× | 0 / 0 |
| mix-many | 1.009× | 1.094× | 1.013× | 1.009–1.015× | 1.05× | 0.71× | 0 / 0 |
| mix-both | 0.965× | 1.003× | 0.989× | 0.962–1.003× | 0.99× | 0.63× | 0 / 0 |
| composite-sparse | 0.972× | 1.003× | 0.989× | 0.972–0.998× | 0.94× | 1.09× | 0 / 0 |
| composite-one | 0.985× | 1.054× | 1.000× | 0.985–1.027× | 0.97× | 0.91× | 0 / 0 |
| composite-hot | 0.959× | 1.003× | 0.995× | 0.967–1.003× | 1.00× | 1.22× | 0 / 0 |
| composite-wide | 1.229× | 0.951× | 1.085× | 1.013–1.172× | 1.11× | 0.70× | 0 / 0 |
| distinct-one | 0.994× | 0.969× | 0.975× | 0.969–0.989× | 0.98× | 1.24× | 0 / 0 |
| distinct-wide | 0.930× | 0.905× | 0.913× | 0.887–0.934× | 0.88× | 1.76× | 0 / 0 |
| distinct-hot | 0.944× | 0.966× | 0.963× | 0.922–1.000× | 0.97× | 1.91× | 0 / 0 |
| distinct-sparse | 0.917× | 0.894× | 0.905× | 0.888–0.917× | 0.96× | 1.01× | 0 / 0 |
| self-many-exact | 0.977× | 1.007× | 1.002× | 0.996–1.008× | 1.01× | 1.27× | 0 / 0 |
| self-many-group | 0.974× | 1.049× | 1.017× | 0.986–1.031× | 1.01× | 0.91× | 0 / 0 |
| self-hot-group | 0.980× | 1.002× | 0.992× | 0.990–0.993× | 0.99× | 1.42× | 0 / 0 |
| self-spread-group | 0.982× | 1.043× | 0.999× | 0.974–1.059× | 0.98× | 1.39× | 0 / 0 |
| exact-URL-8 | 0.968× | 1.001× | 0.981× | 0.959–0.985× | 0.98× | 1.33× | 0 / 0 |
| exact-Title-8 | 0.934× | 1.107× | 0.951× | 0.948–0.968× | 0.99× | 1.40× | 0 / 0 |
| short-collisions-exact | 0.960× | 0.933× | 0.959× | 0.933–0.960× | 1.00× | 0.91× | 0 / 0 |

[stream48-a](stream48-a.csv) · [stream48-b](stream48-b.csv)
