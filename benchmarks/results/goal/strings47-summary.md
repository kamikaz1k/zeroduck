## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 24 measured rounds, 12 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 13 to 17 in A and 13 to 19 in B.

The 6 included queries from the expanded panel and the 21 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| page-compared | Panel cases | 1.006× | 1.91× | 1.022× | 1.89× | 1/6 |
| page-compared | Other inputs | 1.000× | 1.20× | 0.963× | 1.21× | 7/21 |
| compare-lines | Panel cases | 1.026× | 1.93× | 1.022× | 1.89× | 3/6 |
| compare-lines | Other inputs | 0.996× | 1.20× | 0.998× | 1.25× | 7/21 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 4-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### page-compared

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 0.905× | 1.037× | 0.966× | 0.915–0.992× | 0.97× | 1.55× | 0 / 1 |
| Q13 phrase ranking | 1.010× | 1.062× | 1.016× | 0.985–1.084× | 1.02× | 1.58× | 0 / 1 |
| Q14 distinct users by phrase | 1.061× | 0.901× | 1.008× | 0.981–1.029× | 1.01× | 2.22× | 3 / 4 |
| Q15 engine and phrase ranking | 1.072× | 0.997× | 1.056× | 1.030–1.063× | 1.02× | 1.69× | 0 / 1 |
| exact-Title-8 | 0.983× | 1.021× | 1.012× | 0.983–1.028× | 1.02× | 1.39× | 0 / 0 |
| exact-URL-8 | 0.863× | 1.055× | 0.982× | 0.941–1.009× | 1.00× | 1.37× | 0 / 0 |
| exact-Referer-8 | 0.923× | 0.979× | 0.979× | 0.946–0.986× | 0.99× | 1.30× | 1 / 0 |
| mix-long | 1.009× | 1.002× | 1.005× | 0.993–1.029× | 1.00× | 0.97× | 0 / 0 |
| exact-MobilePhoneModel-8 | 0.974× | 0.959× | 0.959× | 0.947–0.990× | 1.00× | 3.93× | 0 / 0 |
| many-dense-SNAPPY-group | 1.079× | 1.013× | 1.029× | 1.013–1.042× | 1.03× | 0.60× | 0 / 0 |
| self-hot-group | 1.009× | 0.990× | 0.992× | 0.988–0.994× | 1.01× | 1.47× | 0 / 0 |
| self-dict-group | 1.067× | 0.995× | 1.043× | 0.996–1.055× | 1.07× | 1.63× | 0 / 0 |
| self-spread-group | 1.016× | 0.990× | 0.991× | 0.991–1.003× | 0.99× | 1.53× | 0 / 0 |
| short-variable-exact | 1.016× | 1.036× | 1.022× | 1.017–1.036× | 1.01× | 1.13× | 0 / 0 |
| short-be2-group | 1.055× | 0.972× | 1.006× | 0.981–1.020× | 1.00× | 1.65× | 0 / 0 |
| short-be16-group | 1.011× | 1.039× | 1.022× | 1.014–1.039× | 1.07× | 0.80× | 0 / 0 |
| short-collisions-exact | 0.908× | 0.902× | 0.905× | 0.901–0.908× | 0.91× | 0.92× | 0 / 0 |
| Q37 URL ranking | 0.990× | 0.996× | 0.996× | 0.984–1.001× | 1.00× | 2.01× | 0 / 0 |
| Q38 Title ranking | 0.976× | 1.016× | 0.993× | 0.981–1.001× | 1.00× | 2.62× | 0 / 0 |
| equal-none-small-exact | 0.959× | 0.949× | 0.954× | 0.931–0.977× | 0.99× | 1.08× | 0 / 0 |
| equal-none-border-exact | 1.057× | 0.935× | 1.045× | 1.016–1.057× | 1.00× | 1.21× | 0 / 0 |
| equal-none-medium-exact | 1.087× | 1.019× | 1.056× | 1.019–1.084× | 1.03× | 1.28× | 0 / 0 |
| equal-none-longer-exact | 1.036× | 1.033× | 1.033× | 1.023–1.047× | 1.02× | 1.53× | 0 / 0 |
| equal-snappy-longer-group | 1.004× | 1.010× | 1.007× | 1.004–1.012× | 1.00× | 1.20× | 0 / 0 |
| equal-snappy-medium-group | 0.989× | 1.015× | 1.010× | 1.003–1.015× | 1.01× | 0.89× | 0 / 0 |
| equal-snappy-border-group | 1.020× | 0.993× | 0.995× | 0.986–1.018× | 1.01× | 0.77× | 0 / 0 |
| equal-snappy-small-group | 0.973× | 0.964× | 0.973× | 0.961–0.976× | 0.99× | 0.84× | 0 / 0 |

### compare-lines

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 0.993× | 1.049× | 1.022× | 1.001–1.049× | 1.01× | 1.58× | 0 / 2 |
| Q13 phrase ranking | 1.055× | 0.994× | 1.049× | 0.983–1.078× | 1.02× | 1.61× | 0 / 0 |
| Q14 distinct users by phrase | 1.052× | 0.971× | 1.013× | 0.996–1.029× | 1.02× | 2.21× | 3 / 3 |
| Q15 engine and phrase ranking | 1.058× | 1.028× | 1.053× | 1.050–1.060× | 1.04× | 1.65× | 0 / 0 |
| exact-Title-8 | 1.019× | 1.020× | 1.019× | 1.011–1.035× | 1.04× | 1.47× | 0 / 0 |
| exact-URL-8 | 1.031× | 1.036× | 1.031× | 1.026–1.050× | 1.04× | 1.44× | 0 / 0 |
| exact-Referer-8 | 0.879× | 0.986× | 0.930× | 0.911–0.946× | 0.94× | 1.32× | 1 / 1 |
| mix-long | 1.059× | 0.977× | 0.994× | 0.967–1.026× | 0.97× | 0.99× | 0 / 0 |
| exact-MobilePhoneModel-8 | 1.022× | 0.956× | 0.977× | 0.960–0.987× | 1.00× | 4.00× | 0 / 0 |
| many-dense-SNAPPY-group | 0.994× | 1.007× | 1.006× | 0.970–1.052× | 0.98× | 0.60× | 0 / 0 |
| self-hot-group | 1.019× | 0.995× | 0.999× | 0.995–1.004× | 1.01× | 1.49× | 0 / 0 |
| self-dict-group | 1.008× | 1.012× | 1.012× | 1.005–1.022× | 1.04× | 1.59× | 0 / 0 |
| self-spread-group | 0.935× | 0.989× | 0.980× | 0.971–0.989× | 0.99× | 1.48× | 0 / 0 |
| short-variable-exact | 0.993× | 1.069× | 1.030× | 0.997–1.046× | 1.00× | 1.15× | 0 / 0 |
| short-be2-group | 1.046× | 1.008× | 1.033× | 0.988–1.046× | 1.00× | 1.71× | 0 / 0 |
| short-be16-group | 1.005× | 0.967× | 0.988× | 0.967–1.005× | 1.00× | 0.80× | 0 / 0 |
| short-collisions-exact | 0.904× | 0.846× | 0.878× | 0.871–0.901× | 0.87× | 0.93× | 0 / 0 |
| Q37 URL ranking | 1.004× | 1.018× | 1.014× | 1.008–1.019× | 1.04× | 2.11× | 0 / 0 |
| Q38 Title ranking | 1.004× | 1.009× | 1.007× | 1.001–1.013× | 0.99× | 2.63× | 0 / 0 |
| equal-none-small-exact | 0.972× | 0.997× | 0.980× | 0.978–1.017× | 1.00× | 1.06× | 0 / 0 |
| equal-none-border-exact | 1.011× | 1.011× | 1.011× | 0.996–1.032× | 1.00× | 1.12× | 0 / 0 |
| equal-none-medium-exact | 0.973× | 1.020× | 0.997× | 0.986–1.010× | 1.05× | 1.21× | 0 / 0 |
| equal-none-longer-exact | 0.995× | 1.044× | 1.034× | 1.008–1.044× | 1.03× | 1.41× | 0 / 0 |
| equal-snappy-longer-group | 1.004× | 1.036× | 1.006× | 1.000–1.020× | 1.02× | 1.18× | 0 / 0 |
| equal-snappy-medium-group | 0.949× | 1.022× | 1.015× | 1.011–1.015× | 1.00× | 0.88× | 0 / 0 |
| equal-snappy-border-group | 1.055× | 1.035× | 1.040× | 1.030–1.049× | 1.01× | 0.83× | 0 / 0 |
| equal-snappy-small-group | 0.986× | 0.924× | 0.967× | 0.946–0.986× | 1.00× | 0.85× | 0 / 0 |

[strings47-a](strings47-a.csv) · [strings47-b](strings47-b.csv)
