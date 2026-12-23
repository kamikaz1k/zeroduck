## Paired diagnostics against v46 and DuckDB

Apple guest, local files. Each case includes 24 measured rounds, 12 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 13 to 21 in A and 12 to 21 in B.

The 6 included queries from the expanded panel and the 25 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| grow-seven | Panel cases | 0.988× | 1.89× | 1.018× | 1.90× | 2/6 |
| grow-seven | Other inputs | 1.002× | 1.00× | 1.059× | 0.89× | 9/25 |
| grow-span | Panel cases | 1.013× | 1.95× | 0.992× | 1.85× | 2/6 |
| grow-span | Other inputs | 0.768× | 0.77× | 0.140× | 0.12× | 5/25 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 4-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### grow-seven

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| large-8-exact | 1.026× | 1.037× | 1.037× | 1.019–1.047× | 1.02× | 0.64× | 0 / 0 |
| large-17-group | 1.302× | 1.139× | 1.220× | 1.172–1.275× | 1.26× | 0.74× | 0 / 0 |
| large-24-exact | 1.150× | 1.050× | 1.111× | 1.050–1.175× | 1.13× | 0.67× | 0 / 0 |
| Q6 distinct phrases | 0.979× | 0.963× | 0.973× | 0.963–0.996× | 0.96× | 1.68× | 0 / 0 |
| Q13 phrase ranking | 1.000× | 0.995× | 0.996× | 0.983–1.011× | 1.00× | 1.67× | 4 / 2 |
| Q14 distinct users by phrase | 0.948× | 0.992× | 0.973× | 0.953–0.984× | 0.97× | 2.12× | 2 / 1 |
| Q15 engine and phrase ranking | 1.027× | 1.042× | 1.032× | 1.021–1.037× | 1.01× | 1.49× | 0 / 0 |
| Q37 URL ranking | 1.005× | 1.018× | 1.010× | 1.003–1.018× | 1.00× | 2.04× | 0 / 0 |
| Q38 Title ranking | 0.981× | 0.929× | 0.948× | 0.929–0.963× | 0.95× | 2.55× | 0 / 0 |
| phrases8 | 1.000× | 0.991× | 0.991× | 0.987–1.002× | 0.99× | 1.30× | 0 / 0 |
| top8 | 0.910× | 1.013× | 0.994× | 0.992–1.009× | 0.98× | 1.29× | 0 / 0 |
| report-Q14-8 | 0.830× | 1.004× | 0.949× | 0.928–0.978× | 0.94× | 1.53× | 0 / 0 |
| report-Q15-8 | 0.986× | 1.014× | 0.996× | 0.995–1.014× | 0.99× | 1.16× | 0 / 0 |
| self-spread-group | 1.020× | 1.003× | 1.006× | 1.003–1.013× | 1.01× | 1.52× | 0 / 0 |
| self-many-group | 1.004× | 0.999× | 0.999× | 0.989–1.006× | 1.00× | 0.94× | 0 / 0 |
| self-hot-group | 0.974× | 1.006× | 1.002× | 0.995–1.011× | 0.99× | 1.48× | 0 / 0 |
| self-many-exact | 0.931× | 0.988× | 0.977× | 0.958–0.988× | 0.98× | 1.27× | 0 / 0 |
| many-dense-SNAPPY-group | 1.047× | 0.991× | 1.018× | 0.996–1.027× | 0.99× | 0.57× | 0 / 0 |
| exact-Title-8 | 0.930× | 0.948× | 0.941× | 0.916–0.962× | 0.93× | 1.28× | 0 / 0 |
| exact-URL-8 | 0.892× | 0.831× | 0.868× | 0.838–0.892× | 0.88× | 1.35× | 0 / 0 |
| exact-Referer-8 | 0.918× | 0.897× | 0.900× | 0.896–0.902× | 0.89× | 1.25× | 0 / 0 |
| short-be7-group | 0.996× | 0.968× | 0.991× | 0.979–1.003× | 0.97× | 1.41× | 0 / 0 |
| short-collisions-exact | 1.042× | 1.017× | 1.037× | 1.017–1.039× | 1.02× | 1.13× | 0 / 0 |
| large-1-exact | 0.991× | 1.044× | 1.030× | 0.991–1.044× | 0.99× | 0.75× | 0 / 0 |
| large-2-exact | 1.027× | 1.036× | 1.036× | 1.030–1.058× | 1.02× | 0.80× | 0 / 0 |
| large-4-exact | 0.842× | 0.799× | 0.823× | 0.801–0.842× | 0.81× | 0.64× | 0 / 0 |
| large-12-exact | 1.112× | 1.355× | 1.145× | 1.131–1.206× | 1.17× | 0.66× | 0 / 0 |
| short-be3-group | 1.012× | 1.026× | 1.023× | 0.997–1.026× | 1.06× | 1.54× | 0 / 0 |
| mix-high | 0.984× | 0.974× | 0.978× | 0.970–0.988× | 0.97× | 0.71× | 0 / 0 |
| mix-long | 1.153× | 0.993× | 1.016× | 0.980–1.029× | 1.02× | 0.98× | 0 / 0 |
| composite-wide | 1.037× | 1.029× | 1.029× | 1.018–1.042× | 1.02× | 0.71× | 0 / 0 |

### grow-span

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| large-8-exact | 0.570× | 0.615× | 0.596× | 0.531–0.613× | 0.57× | 0.36× | 0 / 0 |
| large-17-group | 0.214× | 0.208× | 0.211× | 0.208–0.214× | 0.21× | 0.14× | 0 / 0 |
| large-24-exact | 0.055× | 0.055× | 0.055× | 0.053–0.056× | 0.06× | 0.04× | 0 / 0 |
| Q6 distinct phrases | 1.028× | 0.987× | 1.019× | 1.000–1.032× | 1.00× | 1.67× | 0 / 1 |
| Q13 phrase ranking | 0.999× | 1.050× | 1.017× | 1.011–1.050× | 1.01× | 1.81× | 4 / 7 |
| Q14 distinct users by phrase | 0.833× | 1.006× | 0.988× | 0.923–0.997× | 0.98× | 2.20× | 2 / 4 |
| Q15 engine and phrase ranking | 1.013× | 1.007× | 1.013× | 1.000–1.025× | 1.00× | 1.48× | 0 / 0 |
| Q37 URL ranking | 1.008× | 1.039× | 1.022× | 1.008–1.039× | 1.01× | 2.10× | 0 / 0 |
| Q38 Title ranking | 0.984× | 1.036× | 1.018× | 1.000–1.036× | 1.01× | 2.66× | 0 / 0 |
| phrases8 | 0.974× | 0.996× | 0.993× | 0.987–1.000× | 1.01× | 1.27× | 0 / 0 |
| top8 | 1.020× | 0.997× | 0.997× | 0.997–0.998× | 1.01× | 1.37× | 0 / 0 |
| report-Q14-8 | 0.987× | 1.005× | 1.001× | 1.001–1.002× | 1.00× | 1.56× | 0 / 0 |
| report-Q15-8 | 1.019× | 1.000× | 1.001× | 0.997–1.009× | 0.99× | 1.12× | 0 / 0 |
| self-spread-group | 0.994× | 1.002× | 0.998× | 0.995–1.005× | 1.01× | 1.52× | 0 / 0 |
| self-many-group | 0.990× | 0.979× | 0.987× | 0.979–0.992× | 0.99× | 0.92× | 0 / 0 |
| self-hot-group | 0.994× | 1.001× | 1.001× | 0.983–1.007× | 0.98× | 1.46× | 0 / 0 |
| self-many-exact | 0.997× | 0.974× | 0.978× | 0.970–0.994× | 0.98× | 1.22× | 0 / 0 |
| many-dense-SNAPPY-group | 1.018× | 1.011× | 1.016× | 1.011–1.018× | 1.00× | 0.59× | 0 / 0 |
| exact-Title-8 | 0.849× | 0.876× | 0.864× | 0.830–0.878× | 0.90× | 1.24× | 0 / 0 |
| exact-URL-8 | 0.854× | 0.898× | 0.856× | 0.836–0.894× | 0.91× | 1.31× | 0 / 0 |
| exact-Referer-8 | 0.903× | 0.880× | 0.886× | 0.879–0.921× | 0.91× | 1.27× | 0 / 0 |
| short-be7-group | 0.989× | 1.050× | 1.000× | 0.993–1.008× | 1.01× | 1.52× | 0 / 0 |
| short-collisions-exact | 1.017× | 1.007× | 1.010× | 1.000–1.017× | 1.01× | 1.12× | 0 / 0 |
| large-1-exact | 0.992× | 0.990× | 0.990× | 0.970–0.994× | 1.00× | 0.73× | 0 / 0 |
| large-2-exact | 1.004× | 0.996× | 0.996× | 0.986–1.016× | 1.00× | 0.77× | 0 / 0 |
| large-4-exact | 0.793× | 0.771× | 0.771× | 0.763–0.798× | 0.78× | 0.61× | 0 / 0 |
| large-12-exact | 0.354× | 0.397× | 0.373× | 0.369–0.383× | 0.37× | 0.21× | 0 / 0 |
| short-be3-group | 1.001× | 0.995× | 0.997× | 0.987–1.009× | 1.04× | 1.51× | 0 / 0 |
| mix-high | 0.963× | 1.033× | 1.009× | 0.995–1.033× | 1.00× | 0.70× | 0 / 0 |
| mix-long | 1.123× | 1.037× | 1.063× | 1.040–1.082× | 1.07× | 1.00× | 0 / 0 |
| composite-wide | 1.003× | 1.011× | 1.011× | 1.005–1.016× | 0.99× | 0.68× | 0 / 0 |

[seven47-a](seven47-a.csv) · [seven47-b](seven47-b.csv)
