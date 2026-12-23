## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 24 measured rounds, 12 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 14 to 19 in A and 14 to 19 in B.

The 8 included queries from the expanded panel and the 16 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| claim-base | Panel cases | 1.019× | 2.01× | 0.998× | 1.94× | 3/8 |
| claim-base | Other inputs | 0.999× | 0.93× | 0.990× | 0.92× | 4/16 |
| claim-both | Panel cases | 0.988× | 2.00× | 1.003× | 1.95× | 1/8 |
| claim-both | Other inputs | 1.011× | 0.94× | 0.995× | 0.92× | 6/16 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 4-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### claim-base

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q15 engine and phrase ranking | 1.013× | 1.072× | 1.039× | 1.005–1.077× | 1.03× | 1.70× | 0 / 0 |
| report-Q15-8 | 0.982× | 0.998× | 0.983× | 0.982–0.992× | 0.99× | 1.17× | 0 / 0 |
| mix-high | 1.019× | 1.013× | 1.016× | 1.004–1.026× | 0.98× | 0.64× | 0 / 0 |
| mix-dense | 0.940× | 1.000× | 0.981× | 0.972–0.989× | 1.00× | 0.51× | 0 / 0 |
| mix-low | 0.838× | 1.084× | 1.029× | 0.992–1.060× | 1.03× | 0.64× | 0 / 0 |
| mix-long | 0.990× | 1.009× | 1.009× | 1.007–1.009× | 1.00× | 1.09× | 0 / 0 |
| mix-many | 1.012× | 1.040× | 1.023× | 1.012–1.034× | 1.03× | 0.66× | 0 / 0 |
| mix-both | 1.008× | 1.027× | 1.008× | 1.004–1.031× | 0.98× | 0.62× | 0 / 0 |
| composite-one | 0.923× | 1.038× | 0.948× | 0.935–0.987× | 1.04× | 0.96× | 0 / 0 |
| composite-sparse | 1.000× | 1.027× | 1.009× | 1.000–1.018× | 1.01× | 1.17× | 0 / 0 |
| composite-wide | 0.976× | 0.995× | 0.988× | 0.980–0.993× | 0.98× | 0.71× | 0 / 0 |
| composite-hot | 1.003× | 1.034× | 1.028× | 1.021–1.031× | 1.02× | 1.19× | 0 / 0 |
| Q6 distinct phrases | 1.153× | 0.973× | 1.045× | 1.008–1.079× | 1.05× | 1.64× | 0 / 0 |
| Q13 phrase ranking | 1.022× | 1.070× | 1.059× | 0.988–1.070× | 1.03× | 1.63× | 2 / 2 |
| Q14 distinct users by phrase | 1.026× | 0.965× | 1.008× | 0.972–1.026× | 1.02× | 2.28× | 0 / 0 |
| Q11 distinct users by model | 0.977× | 0.992× | 0.983× | 0.956–0.990× | 0.99× | 2.49× | 0 / 0 |
| Q9 distinct users by region | 1.011× | 0.967× | 0.996× | 0.978–1.010× | 1.01× | 1.88× | 0 / 0 |
| Q37 URL ranking | 1.036× | 1.012× | 1.026× | 1.019–1.031× | 1.01× | 2.09× | 0 / 0 |
| Q38 Title ranking | 0.987× | 1.020× | 1.000× | 0.987–1.017× | 1.00× | 2.64× | 0 / 0 |
| self-many-group | 0.979× | 1.007× | 0.997× | 0.979–1.007× | 0.99× | 0.92× | 0 / 0 |
| exact-URL-8 | 1.099× | 0.960× | 0.999× | 0.979–1.019× | 1.00× | 1.32× | 0 / 0 |
| distinct-hot | 0.979× | 0.996× | 0.996× | 0.946–1.002× | 1.02× | 1.96× | 0 / 0 |
| pairs-runs | 0.994× | 1.003× | 1.003× | 0.989–1.011× | 0.99× | 2.20× | 0 / 0 |
| pairs-taxi | 0.965× | 0.970× | 0.966× | 0.959–0.979× | 0.97× | 0.56× | 0 / 0 |

### claim-both

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q15 engine and phrase ranking | 0.901× | 1.053× | 0.978× | 0.952–0.993× | 0.98× | 1.59× | 0 / 0 |
| report-Q15-8 | 1.002× | 1.012× | 1.008× | 1.000–1.012× | 1.00× | 1.20× | 0 / 0 |
| mix-high | 0.987× | 0.965× | 0.971× | 0.910–1.034× | 1.03× | 0.62× | 0 / 0 |
| mix-dense | 0.963× | 1.026× | 1.007× | 1.007–1.010× | 0.99× | 0.50× | 0 / 0 |
| mix-low | 1.118× | 1.002× | 1.010× | 1.002–1.018× | 1.03× | 0.71× | 0 / 0 |
| mix-long | 0.976× | 0.985× | 0.985× | 0.983–0.985× | 0.99× | 1.05× | 0 / 0 |
| mix-many | 1.130× | 1.126× | 1.130× | 1.117–1.139× | 1.10× | 0.68× | 0 / 0 |
| mix-both | 1.064× | 0.985× | 1.031× | 1.017–1.064× | 1.02× | 0.64× | 0 / 0 |
| composite-one | 0.999× | 1.010× | 1.001× | 0.999–1.006× | 1.00× | 1.00× | 0 / 0 |
| composite-sparse | 0.953× | 0.957× | 0.953× | 0.936–0.960× | 0.98× | 1.11× | 0 / 0 |
| composite-wide | 1.040× | 1.019× | 1.033× | 1.032–1.037× | 1.02× | 0.73× | 0 / 0 |
| composite-hot | 1.070× | 1.005× | 1.046× | 0.972–1.068× | 1.05× | 1.18× | 0 / 0 |
| Q6 distinct phrases | 1.146× | 0.993× | 1.029× | 0.989–1.063× | 1.03× | 1.62× | 0 / 0 |
| Q13 phrase ranking | 0.993× | 0.967× | 0.975× | 0.967–1.033× | 0.97× | 1.64× | 2 / 0 |
| Q14 distinct users by phrase | 0.961× | 1.056× | 1.037× | 1.013–1.047× | 1.03× | 2.30× | 0 / 0 |
| Q11 distinct users by model | 0.977× | 0.950× | 0.965× | 0.935–0.979× | 0.98× | 2.49× | 0 / 0 |
| Q9 distinct users by region | 0.880× | 0.977× | 0.913× | 0.880–0.917× | 0.88× | 1.93× | 0 / 0 |
| Q37 URL ranking | 1.029× | 1.014× | 1.021× | 1.020–1.031× | 0.99× | 2.09× | 0 / 0 |
| Q38 Title ranking | 0.978× | 1.013× | 0.992× | 0.981–1.005× | 1.00× | 2.60× | 0 / 0 |
| self-many-group | 1.036× | 1.009× | 1.036× | 1.014–1.071× | 1.02× | 0.95× | 0 / 0 |
| exact-URL-8 | 1.030× | 0.947× | 0.982× | 0.979–1.004× | 1.01× | 1.31× | 0 / 0 |
| distinct-hot | 0.983× | 1.007× | 0.992× | 0.983–1.002× | 1.02× | 1.98× | 0 / 0 |
| pairs-runs | 1.003× | 0.997× | 0.997× | 0.992–1.009× | 1.00× | 2.33× | 0 / 0 |
| pairs-taxi | 0.995× | 1.050× | 0.998× | 0.979–1.016× | 0.99× | 0.57× | 0 / 0 |

[claim48-a](claim48-a.csv) · [claim48-b](claim48-b.csv)
