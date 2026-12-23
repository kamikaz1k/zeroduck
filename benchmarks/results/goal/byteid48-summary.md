## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 24 measured rounds, 12 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 8 to 16 in A and 12 to 16 in B.

The 4 included queries from the expanded panel and the 24 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| id-refs | Panel cases | 1.024× | 2.12× | 0.918× | 1.88× | 2/4 |
| id-refs | Other inputs | 1.005× | 1.06× | 0.994× | 1.03× | 10/24 |
| id-full | Panel cases | 1.042× | 2.15× | 1.014× | 2.08× | 3/4 |
| id-full | Other inputs | 1.004× | 1.06× | 0.969× | 1.00× | 8/24 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 4-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### id-refs

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q14 distinct users by phrase | 0.939× | 0.810× | 0.910× | 0.888–0.964× | 0.89× | 2.06× | 0 / 0 |
| Q11 distinct users by model | 1.190× | 1.159× | 1.170× | 1.168–1.179× | 1.17× | 2.84× | 0 / 0 |
| Q15 engine and phrase ranking | 1.007× | 0.956× | 0.992× | 0.987–1.004× | 1.00× | 1.68× | 0 / 0 |
| report-Q14-8 | 1.018× | 1.005× | 1.005× | 1.005–1.007× | 1.02× | 1.77× | 0 / 0 |
| report-Q11-8 | 1.152× | 1.126× | 1.141× | 1.129–1.152× | 1.15× | 1.73× | 0 / 0 |
| report-Q9-8 | 0.993× | 0.984× | 0.989× | 0.983–0.997× | 1.00× | 1.32× | 0 / 0 |
| degree-single | 1.003× | 1.022× | 1.011× | 0.993–1.022× | 1.02× | 0.95× | 0 / 0 |
| degree-paired | 1.010× | 1.040× | 1.020× | 1.005–1.030× | 1.01× | 1.04× | 0 / 0 |
| degree-unique | 1.035× | 1.022× | 1.022× | 1.007–1.047× | 1.04× | 1.22× | 0 / 0 |
| degree-common | 1.003× | 1.016× | 1.010× | 0.948–1.090× | 1.07× | 1.29× | 0 / 0 |
| distinct-one | 1.007× | 0.994× | 1.000× | 0.999–1.002× | 1.01× | 1.25× | 0 / 0 |
| distinct-sparse | 1.045× | 1.005× | 1.017× | 1.009–1.045× | 0.98× | 1.11× | 0 / 0 |
| distinct-hot | 0.989× | 1.063× | 1.028× | 1.005–1.057× | 1.05× | 1.99× | 0 / 0 |
| distinct-wide | 0.771× | 0.924× | 0.886× | 0.820–0.961× | 0.91× | 1.76× | 0 / 0 |
| pairs-taxi | 0.993× | 0.986× | 0.993× | 0.950–1.008× | 0.97× | 0.64× | 0 / 0 |
| pairs-shuffled | 1.008× | 1.006× | 1.008× | 0.994–1.020× | 0.99× | 1.40× | 0 / 0 |
| mix-high | 0.996× | 0.966× | 0.977× | 0.966–0.984× | 0.97× | 0.71× | 0 / 0 |
| mix-low | 1.021× | 1.021× | 1.021× | 1.006–1.038× | 1.03× | 0.70× | 0 / 0 |
| report-Q15-8 | 1.026× | 1.018× | 1.024× | 1.022–1.026× | 1.03× | 1.28× | 0 / 0 |
| Q37 URL ranking | 1.059× | 1.022× | 1.041× | 1.018–1.061× | 1.06× | 2.06× | 0 / 0 |
| mix-dense | 1.007× | 0.978× | 0.988× | 0.978–1.018× | 1.01× | 0.53× | 0 / 0 |
| mix-long | 0.992× | 0.994× | 0.994× | 0.989–0.998× | 0.98× | 0.97× | 0 / 0 |
| mix-both | 1.021× | 0.995× | 1.019× | 1.012–1.021× | 1.03× | 0.66× | 0 / 0 |
| mix-many | 0.974× | 1.036× | 1.015× | 1.004–1.025× | 1.01× | 0.66× | 0 / 0 |
| composite-one | 0.975× | 0.974× | 0.974× | 0.967–0.982× | 0.95× | 0.93× | 0 / 0 |
| composite-wide | 0.975× | 1.022× | 0.996× | 0.990–1.036× | 1.03× | 0.75× | 0 / 0 |
| composite-sparse | 1.004× | 0.997× | 0.999× | 0.997–1.004× | 1.00× | 1.21× | 0 / 0 |
| composite-hot | 0.965× | 1.020× | 0.993× | 0.965–1.004× | 0.98× | 1.30× | 0 / 0 |

### id-full

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q14 distinct users by phrase | 1.020× | 1.046× | 1.046× | 1.016–1.137× | 1.04× | 2.32× | 0 / 0 |
| Q11 distinct users by model | 1.132× | 1.129× | 1.132× | 1.122–1.139× | 1.14× | 2.77× | 0 / 0 |
| Q15 engine and phrase ranking | 1.028× | 0.892× | 0.959× | 0.937–0.987× | 0.96× | 1.59× | 0 / 0 |
| report-Q14-8 | 1.003× | 0.988× | 0.994× | 0.986–1.000× | 1.00× | 1.72× | 0 / 0 |
| report-Q11-8 | 1.082× | 1.049× | 1.070× | 1.050–1.106× | 1.11× | 1.70× | 0 / 0 |
| report-Q9-8 | 0.992× | 1.002× | 0.995× | 0.992–0.998× | 1.00× | 1.35× | 0 / 0 |
| degree-single | 1.055× | 1.022× | 1.039× | 1.022–1.067× | 1.06× | 1.00× | 0 / 0 |
| degree-paired | 1.006× | 0.957× | 0.967× | 0.957–1.006× | 0.95× | 0.98× | 0 / 0 |
| degree-unique | 0.946× | 1.039× | 1.025× | 0.956–1.044× | 1.04× | 1.15× | 0 / 0 |
| degree-common | 1.030× | 1.026× | 1.026× | 0.993–1.068× | 1.02× | 1.33× | 0 / 0 |
| distinct-one | 1.028× | 0.968× | 1.002× | 0.987–1.020× | 1.00× | 1.23× | 0 / 0 |
| distinct-sparse | 1.070× | 0.997× | 1.042× | 1.015–1.070× | 1.01× | 1.12× | 0 / 0 |
| distinct-hot | 1.008× | 1.008× | 1.008× | 1.000–1.024× | 1.05× | 1.97× | 0 / 0 |
| distinct-wide | 0.875× | 0.972× | 0.927× | 0.887–0.958× | 0.90× | 1.80× | 0 / 0 |
| pairs-taxi | 0.904× | 0.992× | 0.977× | 0.938–0.987× | 0.98× | 0.61× | 0 / 0 |
| pairs-shuffled | 1.010× | 1.015× | 1.012× | 1.009–1.022× | 1.02× | 1.43× | 0 / 0 |
| mix-high | 1.010× | 0.973× | 0.995× | 0.987–0.998× | 1.00× | 0.71× | 0 / 0 |
| mix-low | 0.998× | 0.970× | 0.984× | 0.975–0.998× | 0.99× | 0.68× | 0 / 0 |
| report-Q15-8 | 1.021× | 1.005× | 1.008× | 1.005–1.013× | 1.01× | 1.31× | 0 / 0 |
| Q37 URL ranking | 1.039× | 1.035× | 1.039× | 1.035–1.043× | 1.04× | 2.08× | 0 / 0 |
| mix-dense | 0.993× | 0.956× | 0.982× | 0.969–0.993× | 1.01× | 0.53× | 0 / 0 |
| mix-long | 0.998× | 1.059× | 1.015× | 0.998–1.055× | 1.03× | 1.03× | 0 / 0 |
| mix-both | 0.993× | 0.995× | 0.995× | 0.988–1.004× | 0.99× | 0.66× | 0 / 0 |
| mix-many | 1.040× | 1.052× | 1.040× | 1.026–1.053× | 1.03× | 0.68× | 0 / 0 |
| composite-one | 0.992× | 0.976× | 0.981× | 0.978–0.983× | 0.99× | 0.94× | 0 / 0 |
| composite-wide | 1.016× | 1.036× | 1.031× | 0.990–1.036× | 1.02× | 0.69× | 0 / 0 |
| composite-sparse | 1.002× | 0.989× | 0.995× | 0.982–1.018× | 1.00× | 1.20× | 0 / 0 |
| composite-hot | 0.960× | 1.014× | 0.994× | 0.960–1.014× | 0.98× | 1.27× | 0 / 0 |

[byteid48-a](byteid48-a.csv) · [byteid48-b](byteid48-b.csv)
