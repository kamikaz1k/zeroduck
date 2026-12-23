## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 24 measured rounds, 12 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 13 to 17 in A and 12 to 18 in B.

The 5 included queries from the expanded panel and the 25 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| offset-four | Panel cases | 1.000× | 1.89× | 1.012× | 1.89× | 2/5 |
| offset-four | Other inputs | 0.996× | 1.08× | 1.008× | 1.21× | 4/25 |
| offset-eight | Panel cases | 0.978× | 1.79× | 0.962× | 1.80× | 0/5 |
| offset-eight | Other inputs | 0.994× | 1.08× | 1.001× | 1.20× | 9/25 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 4-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### offset-four

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q14 distinct users by phrase | 1.014× | 0.971× | 0.985× | 0.971–1.012× | 0.98× | 2.27× | 1 / 0 |
| Q15 engine and phrase ranking | 0.990× | 0.955× | 0.976× | 0.957–0.987× | 0.97× | 1.67× | 2 / 0 |
| Q6 distinct phrases | 0.972× | 0.989× | 0.981× | 0.955–1.005× | 0.98× | 1.55× | 0 / 0 |
| Q13 phrase ranking | 1.036× | 1.043× | 1.036× | 1.028–1.045× | 1.02× | 1.67× | 1 / 0 |
| Q11 distinct users by model | 1.002× | 1.077× | 1.023× | 1.005–1.075× | 1.01× | 2.44× | 0 / 0 |
| report-Q14-8 | 0.976× | 0.998× | 0.993× | 0.982–0.998× | 0.99× | 1.69× | 0 / 0 |
| report-Q15-8 | 1.030× | 1.028× | 1.028× | 1.013–1.030× | 1.01× | 1.25× | 0 / 0 |
| mix-high | 0.940× | 0.993× | 0.971× | 0.943–0.993× | 0.99× | 0.65× | 0 / 0 |
| mix-dense | 1.014× | 1.003× | 1.004× | 0.999–1.016× | 0.98× | 0.53× | 0 / 0 |
| mix-low | 1.018× | 0.986× | 0.993× | 0.965–1.007× | 0.99× | 0.70× | 0 / 0 |
| mix-long | 1.003× | 0.955× | 0.983× | 0.961–1.002× | 0.98× | 0.95× | 0 / 0 |
| mix-many | 1.006× | 0.998× | 1.003× | 0.998–1.022× | 1.01× | 0.64× | 0 / 0 |
| mix-both | 1.023× | 0.979× | 1.004× | 0.992–1.015× | 1.01× | 0.63× | 0 / 0 |
| composite-sparse | 0.989× | 1.073× | 1.000× | 0.996–1.005× | 1.02× | 1.11× | 0 / 0 |
| composite-one | 1.001× | 0.995× | 0.996× | 0.991–1.008× | 1.00× | 0.97× | 0 / 0 |
| composite-hot | 0.989× | 1.023× | 1.023× | 0.989–1.026× | 1.04× | 1.21× | 0 / 0 |
| composite-wide | 1.025× | 0.837× | 0.992× | 0.905–1.005× | 0.97× | 0.70× | 0 / 0 |
| distinct-one | 0.993× | 0.985× | 0.985× | 0.973–1.013× | 0.99× | 1.21× | 0 / 0 |
| distinct-wide | 0.847× | 0.952× | 0.900× | 0.810–1.014× | 0.90× | 1.75× | 0 / 0 |
| distinct-hot | 1.015× | 1.039× | 1.027× | 1.024–1.032× | 1.02× | 1.99× | 0 / 0 |
| distinct-sparse | 1.031× | 0.994× | 1.001× | 1.000–1.002× | 0.99× | 1.10× | 0 / 0 |
| self-many-exact | 0.985× | 1.030× | 1.006× | 0.999–1.016× | 1.00× | 1.28× | 0 / 0 |
| self-many-group | 1.009× | 0.988× | 0.995× | 0.988–1.018× | 0.99× | 0.91× | 0 / 0 |
| self-hot-group | 0.991× | 0.981× | 0.981× | 0.980–0.996× | 0.98× | 1.50× | 0 / 0 |
| self-spread-group | 0.976× | 0.985× | 0.980× | 0.977–0.993× | 0.99× | 1.51× | 0 / 0 |
| exact-URL-8 | 1.054× | 1.069× | 1.061× | 1.054–1.069× | 1.05× | 1.35× | 0 / 0 |
| exact-Title-8 | 0.930× | 1.080× | 0.977× | 0.951–1.014× | 1.01× | 1.41× | 0 / 0 |
| short-collisions-exact | 1.041× | 0.995× | 1.011× | 1.006–1.041× | 1.00× | 1.20× | 0 / 0 |
| degree-single | 1.019× | 0.957× | 1.004× | 0.957–1.019× | 0.99× | 1.04× | 0 / 0 |
| degree-common | 1.020× | 0.995× | 0.995× | 0.988–1.016× | 0.98× | 1.41× | 0 / 0 |

### offset-eight

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q14 distinct users by phrase | 0.838× | 0.925× | 0.894× | 0.864–0.917× | 0.88× | 1.92× | 1 / 0 |
| Q15 engine and phrase ranking | 1.007× | 0.935× | 0.983× | 0.949–1.004× | 1.00× | 1.59× | 2 / 1 |
| Q6 distinct phrases | 1.050× | 0.908× | 1.000× | 0.986–1.012× | 0.99× | 1.56× | 0 / 0 |
| Q13 phrase ranking | 0.999× | 1.018× | 1.013× | 0.996–1.018× | 0.99× | 1.68× | 1 / 0 |
| Q11 distinct users by model | 0.994× | 1.071× | 1.005× | 0.994–1.030× | 0.98× | 2.30× | 0 / 0 |
| report-Q14-8 | 1.007× | 0.986× | 0.999× | 0.990–1.004× | 0.99× | 1.68× | 0 / 0 |
| report-Q15-8 | 1.003× | 1.017× | 1.013× | 1.007–1.017× | 1.00× | 1.24× | 0 / 0 |
| mix-high | 0.918× | 0.969× | 0.967× | 0.952–0.969× | 0.95× | 0.64× | 0 / 0 |
| mix-dense | 0.992× | 1.004× | 1.004× | 0.993–1.012× | 0.99× | 0.52× | 0 / 0 |
| mix-low | 1.026× | 1.000× | 1.007× | 1.000–1.026× | 1.01× | 0.69× | 0 / 0 |
| mix-long | 1.154× | 1.009× | 1.025× | 1.018–1.065× | 1.03× | 0.99× | 0 / 0 |
| mix-many | 1.014× | 0.984× | 1.003× | 0.992–1.008× | 1.02× | 0.65× | 0 / 0 |
| mix-both | 1.019× | 0.975× | 0.995× | 0.989–1.007× | 0.99× | 0.63× | 0 / 0 |
| composite-sparse | 1.013× | 1.062× | 1.029× | 1.017–1.038× | 1.01× | 1.15× | 0 / 0 |
| composite-one | 1.012× | 1.044× | 1.035× | 1.012–1.043× | 1.01× | 0.99× | 0 / 0 |
| composite-hot | 1.012× | 0.983× | 0.983× | 0.947–1.008× | 1.01× | 1.16× | 0 / 0 |
| composite-wide | 1.051× | 0.911× | 0.932× | 0.902–0.982× | 0.98× | 0.70× | 0 / 0 |
| distinct-one | 1.039× | 1.006× | 1.013× | 1.006–1.027× | 1.01× | 1.25× | 0 / 0 |
| distinct-wide | 0.956× | 0.765× | 0.842× | 0.769–0.935× | 0.88× | 1.74× | 0 / 0 |
| distinct-hot | 1.015× | 1.025× | 1.018× | 1.015–1.024× | 1.02× | 1.99× | 0 / 0 |
| distinct-sparse | 1.007× | 0.986× | 0.993× | 0.984–1.002× | 1.00× | 1.07× | 0 / 0 |
| self-many-exact | 0.988× | 1.014× | 0.996× | 0.995–0.998× | 1.00× | 1.27× | 0 / 0 |
| self-many-group | 0.991× | 0.998× | 0.997× | 0.989–1.006× | 0.99× | 0.89× | 0 / 0 |
| self-hot-group | 0.994× | 0.974× | 0.993× | 0.992–0.994× | 0.99× | 1.53× | 0 / 0 |
| self-spread-group | 0.983× | 0.991× | 0.990× | 0.985–0.991× | 0.98× | 1.53× | 0 / 0 |
| exact-URL-8 | 1.001× | 0.974× | 0.990× | 0.979–1.001× | 0.97× | 1.28× | 0 / 0 |
| exact-Title-8 | 0.970× | 1.141× | 0.973× | 0.966–1.001× | 0.98× | 1.41× | 0 / 0 |
| short-collisions-exact | 1.048× | 1.031× | 1.044× | 1.016–1.054× | 1.00× | 1.18× | 0 / 0 |
| degree-single | 0.968× | 0.959× | 0.968× | 0.940–1.004× | 0.94× | 1.02× | 0 / 0 |
| degree-common | 1.057× | 1.060× | 1.057× | 1.020–1.092× | 1.05× | 1.46× | 0 / 0 |

[offset48-a](offset48-a.csv) · [offset48-b](offset48-b.csv)
