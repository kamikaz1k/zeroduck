## Paired diagnostics against page-order and DuckDB

Apple guest, local files. Each case includes 40 measured rounds, 20 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 14 to 31 in A and 16 to 26 in B.

The 6 included queries from the expanded panel and the 14 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| page-offsets | Panel cases | 1.007× | 1.91× | 1.027× | 1.97× | 1/6 |
| page-offsets | Other inputs | 1.001× | 1.09× | 1.007× | 1.22× | 4/14 |
| page-marker | Panel cases | 1.035× | 1.92× | 1.008× | 1.93× | 2/6 |
| page-marker | Other inputs | 1.004× | 1.10× | 1.024× | 1.24× | 5/14 |
| page-compared | Panel cases | 1.065× | 1.96× | 1.069× | 2.05× | 4/6 |
| page-compared | Other inputs | 1.019× | 1.11× | 1.019× | 1.23× | 6/14 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 5-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### page-offsets

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q15 engine and phrase ranking | 1.136× | 1.219× | 1.164× | 1.136–1.186× | 1.19× | 1.80× | 1 / 1 |
| Q14 distinct users by phrase | 0.997× | 0.950× | 0.955× | 0.949–0.988× | 0.98× | 2.11× | 4 / 3 |
| Q11 distinct users by model | 0.967× | 0.990× | 0.977× | 0.972–0.985× | 0.99× | 2.10× | 0 / 0 |
| Q9 distinct users by region | 0.997× | 0.967× | 0.974× | 0.959–0.979× | 0.98× | 2.00× | 0 / 0 |
| Q6 distinct phrases | 0.986× | 0.954× | 0.975× | 0.962–1.005× | 0.98× | 1.72× | 0 / 0 |
| Q13 phrase ranking | 0.989× | 1.016× | 1.008× | 0.998–1.018× | 1.02× | 1.79× | 0 / 0 |
| report-Q9-8 | 0.990× | 1.003× | 0.997× | 0.983–1.007× | 1.00× | 1.23× | 0 / 0 |
| report-Q11-8 | 0.947× | 0.963× | 0.953× | 0.947–0.969× | 1.00× | 1.33× | 0 / 0 |
| report-Q14-8 | 0.986× | 0.991× | 0.991× | 0.989–0.997× | 0.99× | 1.60× | 0 / 0 |
| report-Q15-8 | 1.079× | 1.085× | 1.082× | 1.076–1.087× | 1.07× | 1.19× | 0 / 0 |
| composite-hot | 1.051× | 0.981× | 1.025× | 0.996–1.045× | 1.02× | 1.22× | 0 / 0 |
| composite-wide | 0.979× | 1.009× | 0.989× | 0.984–1.002× | 0.99× | 0.72× | 0 / 0 |
| mix-low | 1.006× | 1.038× | 1.012× | 1.004–1.033× | 1.01× | 0.67× | 0 / 0 |
| mix-high | 0.979× | 0.967× | 0.972× | 0.963–0.977× | 0.99× | 0.68× | 0 / 0 |
| mix-long | 1.011× | 1.031× | 1.019× | 1.004–1.028× | 1.00× | 0.97× | 0 / 0 |
| mix-dense | 0.978× | 1.015× | 0.993× | 0.985–1.001× | 1.00× | 0.51× | 0 / 0 |
| distinct-hot | 1.010× | 1.042× | 1.014× | 1.011–1.017× | 1.02× | 1.96× | 0 / 0 |
| distinct-sparse | 1.012× | 0.991× | 1.005× | 0.992–1.014× | 1.01× | 1.15× | 0 / 0 |
| distinct-wide | 1.087× | 0.932× | 0.989× | 0.977–1.032× | 0.98× | 1.84× | 0 / 0 |
| pairs-shuffled | 0.984× | 0.993× | 0.984× | 0.981–0.987× | 0.98× | 1.34× | 0 / 0 |

### page-marker

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q15 engine and phrase ranking | 1.110× | 0.930× | 1.074× | 1.067–1.077× | 1.09× | 1.58× | 1 / 0 |
| Q14 distinct users by phrase | 1.122× | 1.088× | 1.098× | 1.086–1.138× | 1.12× | 2.39× | 4 / 3 |
| Q11 distinct users by model | 1.111× | 1.069× | 1.074× | 1.054–1.100× | 1.08× | 2.33× | 0 / 0 |
| Q9 distinct users by region | 1.019× | 0.977× | 0.997× | 0.974–1.011× | 1.00× | 1.91× | 0 / 0 |
| Q6 distinct phrases | 0.944× | 1.020× | 0.983× | 0.963–1.018× | 0.98× | 1.69× | 0 / 0 |
| Q13 phrase ranking | 0.978× | 1.021× | 0.989× | 0.982–1.015× | 0.98× | 1.76× | 0 / 0 |
| report-Q9-8 | 0.991× | 0.995× | 0.992× | 0.977–0.995× | 0.99× | 1.25× | 0 / 0 |
| report-Q11-8 | 0.990× | 1.030× | 1.021× | 1.013–1.030× | 1.03× | 1.40× | 0 / 0 |
| report-Q14-8 | 1.028× | 1.067× | 1.047× | 1.038–1.067× | 1.06× | 1.69× | 0 / 0 |
| report-Q15-8 | 1.079× | 1.069× | 1.076× | 1.070–1.079× | 1.09× | 1.20× | 0 / 0 |
| composite-hot | 1.030× | 0.942× | 0.987× | 0.983–0.994× | 1.00× | 1.23× | 0 / 0 |
| composite-wide | 0.999× | 1.009× | 1.003× | 0.997–1.009× | 1.00× | 0.72× | 0 / 0 |
| mix-low | 0.969× | 0.992× | 0.977× | 0.961–0.991× | 0.98× | 0.66× | 0 / 0 |
| mix-high | 1.014× | 1.006× | 1.010× | 1.005–1.012× | 1.01× | 0.72× | 0 / 0 |
| mix-long | 1.017× | 0.993× | 1.006× | 1.005–1.007× | 1.01× | 0.96× | 0 / 0 |
| mix-dense | 1.006× | 1.019× | 1.014× | 1.003–1.017× | 1.01× | 0.52× | 0 / 0 |
| distinct-hot | 0.982× | 1.012× | 0.992× | 0.984–1.003× | 1.00× | 1.93× | 0 / 0 |
| distinct-sparse | 1.009× | 1.036× | 1.017× | 1.012–1.020× | 1.01× | 1.14× | 0 / 0 |
| distinct-wide | 0.924× | 0.929× | 0.924× | 0.896–0.972× | 0.98× | 1.81× | 0 / 0 |
| pairs-shuffled | 0.990× | 1.004× | 0.998× | 0.997–1.002× | 1.00× | 1.34× | 0 / 0 |

### page-compared

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q15 engine and phrase ranking | 1.094× | 1.264× | 1.154× | 1.147–1.160× | 1.16× | 1.82× | 1 / 2 |
| Q14 distinct users by phrase | 1.041× | 1.035× | 1.041× | 0.999–1.071× | 1.04× | 2.19× | 4 / 4 |
| Q11 distinct users by model | 1.070× | 1.111× | 1.086× | 1.082–1.087× | 1.09× | 2.30× | 0 / 0 |
| Q9 distinct users by region | 1.023× | 0.939× | 0.982× | 0.951–1.016× | 0.97× | 1.88× | 0 / 0 |
| Q6 distinct phrases | 1.019× | 0.978× | 1.012× | 0.981–1.019× | 1.00× | 1.67× | 0 / 0 |
| Q13 phrase ranking | 1.197× | 1.079× | 1.124× | 1.068–1.162× | 1.11× | 1.99× | 0 / 0 |
| report-Q9-8 | 0.995× | 0.999× | 0.995× | 0.993–1.005× | 0.99× | 1.24× | 0 / 0 |
| report-Q11-8 | 0.993× | 1.025× | 1.020× | 0.999–1.029× | 1.05× | 1.39× | 0 / 0 |
| report-Q14-8 | 1.078× | 1.060× | 1.060× | 1.054–1.071× | 1.07× | 1.72× | 0 / 0 |
| report-Q15-8 | 1.080× | 1.069× | 1.075× | 1.072–1.077× | 1.08× | 1.19× | 0 / 0 |
| composite-hot | 1.008× | 1.019× | 1.008× | 0.997–1.023× | 1.03× | 1.25× | 0 / 0 |
| composite-wide | 0.984× | 0.985× | 0.984× | 0.975–0.994× | 0.98× | 0.71× | 0 / 0 |
| mix-low | 0.986× | 1.021× | 1.008× | 0.999–1.020× | 1.01× | 0.66× | 0 / 0 |
| mix-high | 0.969× | 1.012× | 1.004× | 0.999–1.015× | 1.00× | 0.68× | 0 / 0 |
| mix-long | 1.014× | 1.000× | 1.010× | 1.008–1.018× | 1.01× | 0.99× | 0 / 0 |
| mix-dense | 1.021× | 1.011× | 1.015× | 1.011–1.023× | 1.01× | 0.52× | 0 / 0 |
| distinct-hot | 1.004× | 0.999× | 1.000× | 0.991–1.006× | 1.01× | 1.92× | 0 / 0 |
| distinct-sparse | 1.060× | 1.020× | 1.037× | 1.035–1.051× | 1.02× | 1.15× | 0 / 0 |
| distinct-wide | 1.037× | 1.047× | 1.047× | 1.022–1.079× | 1.05× | 2.00× | 0 / 0 |
| pairs-shuffled | 0.993× | 1.015× | 1.000× | 0.993–1.017× | 1.00× | 1.35× | 0 / 0 |

[cross47-a](cross47-a.csv) · [cross47-b](cross47-b.csv)
