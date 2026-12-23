## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 40 measured rounds, 20 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 15 to 22 in A and 12 to 19 in B.

The 9 included queries from the expanded panel and the 29 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| direct-index-next | Panel cases | 1.026× | 2.14× | 1.075× | 2.14× | 5/9 |
| direct-index-next | Other inputs | 1.002× | 1.35× | 1.078× | 1.03× | 7/29 |
| fused-sign | Panel cases | 1.025× | 2.13× | 1.010× | 2.01× | 5/9 |
| fused-sign | Other inputs | 1.005× | 1.36× | 1.071× | 1.02× | 6/29 |
| fused-once | Panel cases | 1.050× | 2.18× | 1.069× | 2.12× | 7/9 |
| fused-once | Other inputs | 1.010× | 1.36× | 1.071× | 1.02× | 10/29 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 5-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### direct-index-next

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 1.065× | 1.070× | 1.068× | 1.061–1.076× | 1.07× | 1.73× | 0 / 0 |
| Q13 phrase ranking | 1.060× | 0.869× | 0.943× | 0.906–1.050× | 0.95× | 1.63× | 2 / 1 |
| Q15 engine and phrase ranking | 1.056× | 0.964× | 1.036× | 1.017–1.037× | 1.03× | 1.72× | 0 / 0 |
| Q5 distinct users | 1.009× | 0.943× | 0.986× | 0.980–0.997× | 1.00× | 2.83× | 0 / 0 |
| phrases8 | 0.973× | 0.996× | 0.975× | 0.974–0.988× | 0.99× | 1.26× | 0 / 0 |
| top8 | 1.000× | 0.980× | 0.993× | 0.987–0.995× | 0.99× | 1.22× | 0 / 0 |
| exact-Title-8 | 0.921× | 0.990× | 0.975× | 0.962–0.986× | 0.97× | 1.50× | 0 / 0 |
| exact-URL-8 | 1.016× | 0.987× | 0.995× | 0.988–0.997× | 1.00× | 1.33× | 0 / 0 |
| exact-Referer-8 | 0.987× | 0.971× | 0.976× | 0.968–0.979× | 0.97× | 1.41× | 0 / 0 |
| exact-MobilePhoneModel-8 | 1.011× | 0.998× | 1.003× | 0.992–1.010× | 1.00× | 4.10× | 0 / 0 |
| self-hot-exact | 0.942× | 0.914× | 0.928× | 0.923–0.936× | 0.91× | 1.92× | 0 / 0 |
| self-many-exact | 0.944× | 0.958× | 0.957× | 0.955–0.977× | 0.96× | 1.23× | 0 / 0 |
| self-dict-exact | 1.010× | 1.024× | 1.024× | 1.013–1.032× | 1.01× | 2.26× | 0 / 0 |
| self-spread-exact | 0.920× | 0.926× | 0.925× | 0.921–0.926× | 0.92× | 1.90× | 0 / 0 |
| short-variable-exact | 0.992× | 1.035× | 1.013× | 0.997–1.031× | 1.01× | 1.20× | 0 / 0 |
| short-be2-exact | 0.972× | 0.976× | 0.976× | 0.968–0.977× | 0.98× | 2.29× | 0 / 0 |
| short-le3-exact | 0.938× | 0.966× | 0.955× | 0.940–0.965× | 0.99× | 2.23× | 0 / 0 |
| short-be16-exact | 0.988× | 0.931× | 0.960× | 0.947–0.982× | 0.98× | 0.85× | 0 / 0 |
| short-digits-exact | 1.000× | 1.101× | 1.014× | 1.010–1.043× | 0.99× | 1.44× | 0 / 0 |
| short-collisions-exact | 0.998× | 0.983× | 0.988× | 0.981–1.004× | 1.00× | 1.19× | 0 / 0 |
| equal-none-small-exact | 0.958× | 0.994× | 0.977× | 0.967–1.005× | 0.99× | 1.06× | 0 / 0 |
| equal-none-border-exact | 1.007× | 0.969× | 0.979× | 0.977–0.985× | 0.99× | 1.14× | 0 / 0 |
| equal-none-medium-exact | 1.048× | 1.001× | 1.017× | 1.007–1.026× | 1.01× | 1.22× | 0 / 0 |
| equal-none-longer-exact | 0.964× | 0.992× | 0.982× | 0.977–0.990× | 0.98× | 1.51× | 0 / 0 |
| equal-snappy-small-exact | 1.029× | 0.993× | 0.998× | 0.995–1.008× | 0.99× | 1.08× | 0 / 0 |
| equal-snappy-medium-exact | 1.013× | 0.938× | 0.984× | 0.978–0.994× | 0.99× | 1.20× | 0 / 0 |
| equal-snappy-longer-exact | 1.008× | 0.993× | 0.997× | 0.994–1.005× | 1.00× | 1.39× | 0 / 0 |
| large-4-exact | 0.950× | 0.968× | 0.968× | 0.956–0.980× | 0.97× | 0.77× | 0 / 0 |
| large-12-exact | 1.208× | 1.211× | 1.208× | 1.189–1.232× | 1.23× | 0.64× | 0 / 0 |
| large-17-exact | 1.171× | 1.180× | 1.176× | 1.154–1.190× | 1.20× | 0.60× | 0 / 0 |
| Q37 URL ranking | 1.017× | 1.000× | 1.010× | 1.007–1.017× | 1.01× | 2.09× | 0 / 0 |
| Q9 distinct users by region | 1.081× | 1.069× | 1.079× | 1.048–1.082× | 1.06× | 2.19× | 0 / 0 |
| Q11 distinct users by model | 1.005× | 1.042× | 1.020× | 1.016–1.020× | 1.01× | 2.33× | 0 / 0 |
| Q14 distinct users by phrase | 1.152× | 1.101× | 1.118× | 1.094–1.128× | 1.11× | 2.57× | 2 / 0 |
| Q38 Title ranking | 0.985× | 1.013× | 0.990× | 0.983–1.011× | 0.99× | 2.56× | 0 / 0 |
| pairs-runs | 1.076× | 1.071× | 1.071× | 1.059–1.074× | 1.03× | 2.29× | 0 / 0 |
| pairs-shuffled | 1.080× | 1.124× | 1.108× | 1.100–1.116× | 1.08× | 1.49× | 0 / 0 |
| self-many-group | 0.979× | 1.003× | 0.984× | 0.978–0.996× | 0.97× | 0.90× | 0 / 0 |

### fused-sign

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 1.120× | 1.059× | 1.073× | 1.062–1.093× | 1.07× | 1.79× | 0 / 1 |
| Q13 phrase ranking | 0.999× | 1.006× | 1.006× | 0.998–1.014× | 1.00× | 1.70× | 2 / 1 |
| Q15 engine and phrase ranking | 1.034× | 1.067× | 1.042× | 1.029–1.049× | 1.05× | 1.73× | 0 / 0 |
| Q5 distinct users | 1.016× | 0.931× | 0.968× | 0.954–0.973× | 0.97× | 2.75× | 0 / 0 |
| phrases8 | 1.022× | 1.025× | 1.024× | 1.021–1.025× | 1.02× | 1.32× | 0 / 0 |
| top8 | 0.992× | 0.969× | 0.984× | 0.978–0.989× | 0.97× | 1.23× | 0 / 0 |
| exact-Title-8 | 0.997× | 0.980× | 0.987× | 0.976–1.000× | 0.98× | 1.55× | 0 / 0 |
| exact-URL-8 | 1.075× | 1.079× | 1.078× | 1.072–1.081× | 1.05× | 1.41× | 0 / 0 |
| exact-Referer-8 | 1.000× | 1.042× | 1.026× | 1.004–1.040× | 1.02× | 1.44× | 0 / 0 |
| exact-MobilePhoneModel-8 | 0.965× | 0.993× | 0.968× | 0.964–0.988× | 0.99× | 4.02× | 0 / 0 |
| self-hot-exact | 0.909× | 0.890× | 0.894× | 0.887–0.898× | 0.89× | 1.90× | 0 / 0 |
| self-many-exact | 0.965× | 0.987× | 0.965× | 0.965–0.980× | 0.98× | 1.26× | 0 / 0 |
| self-dict-exact | 0.963× | 1.010× | 0.992× | 0.977–1.005× | 1.01× | 2.19× | 0 / 0 |
| self-spread-exact | 0.936× | 0.923× | 0.930× | 0.928–0.935× | 0.91× | 1.89× | 0 / 0 |
| short-variable-exact | 1.002× | 0.974× | 0.994× | 0.989–0.997× | 0.98× | 1.16× | 0 / 0 |
| short-be2-exact | 0.999× | 1.005× | 1.004× | 0.993–1.008× | 0.99× | 2.39× | 0 / 0 |
| short-le3-exact | 0.928× | 0.954× | 0.954× | 0.943–0.960× | 0.97× | 2.22× | 0 / 0 |
| short-be16-exact | 1.001× | 0.989× | 0.989× | 0.967–1.013× | 1.01× | 0.90× | 0 / 0 |
| short-digits-exact | 0.971× | 0.995× | 0.975× | 0.962–0.992× | 0.98× | 1.39× | 0 / 0 |
| short-collisions-exact | 1.055× | 0.979× | 1.007× | 0.985–1.025× | 1.00× | 1.22× | 0 / 0 |
| equal-none-small-exact | 1.030× | 0.992× | 1.011× | 1.000–1.019× | 1.05× | 1.09× | 0 / 0 |
| equal-none-border-exact | 0.984× | 0.994× | 0.986× | 0.984–0.989× | 0.99× | 1.19× | 0 / 0 |
| equal-none-medium-exact | 1.013× | 1.000× | 1.004× | 0.992–1.018× | 1.01× | 1.23× | 0 / 0 |
| equal-none-longer-exact | 0.955× | 0.978× | 0.971× | 0.968–0.981× | 0.98× | 1.47× | 0 / 0 |
| equal-snappy-small-exact | 1.011× | 0.991× | 1.008× | 0.998–1.011× | 1.00× | 1.05× | 0 / 0 |
| equal-snappy-medium-exact | 1.119× | 0.987× | 1.022× | 1.009–1.054× | 1.04× | 1.21× | 0 / 0 |
| equal-snappy-longer-exact | 0.996× | 0.986× | 0.996× | 0.984–0.997× | 0.99× | 1.43× | 0 / 0 |
| large-4-exact | 1.040× | 0.997× | 1.010× | 0.999–1.014× | 1.00× | 0.80× | 0 / 0 |
| large-12-exact | 1.153× | 1.135× | 1.140× | 1.118–1.145× | 1.15× | 0.60× | 0 / 0 |
| large-17-exact | 1.190× | 1.135× | 1.160× | 1.129–1.191× | 1.17× | 0.60× | 0 / 0 |
| Q37 URL ranking | 1.000× | 0.995× | 0.995× | 0.988–0.999× | 1.00× | 2.03× | 0 / 0 |
| Q9 distinct users by region | 1.015× | 1.125× | 1.050× | 1.033–1.104× | 1.05× | 2.19× | 0 / 0 |
| Q11 distinct users by model | 1.000× | 1.008× | 1.008× | 1.006–1.014× | 1.01× | 2.31× | 0 / 0 |
| Q14 distinct users by phrase | 1.060× | 1.094× | 1.068× | 1.057–1.083× | 1.08× | 2.27× | 2 / 2 |
| Q38 Title ranking | 1.017× | 1.022× | 1.022× | 1.016–1.024× | 1.00× | 2.62× | 0 / 0 |
| pairs-runs | 1.059× | 1.066× | 1.066× | 1.059–1.070× | 1.05× | 2.33× | 0 / 0 |
| pairs-shuffled | 1.099× | 1.086× | 1.088× | 1.082–1.110× | 1.06× | 1.52× | 0 / 0 |
| self-many-group | 0.963× | 0.967× | 0.964× | 0.956–0.976× | 0.97× | 0.90× | 0 / 0 |

### fused-once

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 1.025× | 1.110× | 1.078× | 1.037–1.115× | 1.08× | 1.76× | 0 / 0 |
| Q13 phrase ranking | 1.076× | 1.080× | 1.080× | 1.047–1.105× | 1.07× | 1.78× | 2 / 0 |
| Q15 engine and phrase ranking | 1.100× | 0.988× | 1.034× | 0.999–1.047× | 1.02× | 1.65× | 0 / 0 |
| Q5 distinct users | 1.114× | 1.019× | 1.034× | 1.026–1.081× | 1.03× | 3.02× | 0 / 0 |
| phrases8 | 1.035× | 1.052× | 1.036× | 1.034–1.043× | 1.03× | 1.33× | 0 / 0 |
| top8 | 0.996× | 0.983× | 0.987× | 0.981–0.992× | 0.98× | 1.24× | 0 / 0 |
| exact-Title-8 | 0.927× | 0.962× | 0.945× | 0.939–0.949× | 0.96× | 1.53× | 0 / 0 |
| exact-URL-8 | 1.096× | 1.077× | 1.077× | 1.060–1.131× | 1.06× | 1.40× | 0 / 0 |
| exact-Referer-8 | 1.016× | 1.015× | 1.015× | 1.014–1.016× | 1.00× | 1.42× | 0 / 0 |
| exact-MobilePhoneModel-8 | 0.980× | 1.031× | 1.004× | 0.997–1.011× | 1.01× | 4.10× | 0 / 0 |
| self-hot-exact | 0.934× | 0.919× | 0.926× | 0.926–0.930× | 0.91× | 1.90× | 0 / 0 |
| self-many-exact | 1.002× | 0.984× | 0.992× | 0.983–1.002× | 1.00× | 1.28× | 0 / 0 |
| self-dict-exact | 0.978× | 1.023× | 0.994× | 0.988–1.011× | 1.01× | 2.29× | 0 / 0 |
| self-spread-exact | 0.936× | 0.900× | 0.925× | 0.918–0.932× | 0.91× | 1.91× | 0 / 0 |
| short-variable-exact | 1.014× | 1.025× | 1.018× | 1.012–1.021× | 1.02× | 1.20× | 0 / 0 |
| short-be2-exact | 0.991× | 1.022× | 1.000× | 0.997–1.013× | 0.99× | 2.34× | 0 / 0 |
| short-le3-exact | 0.942× | 1.001× | 0.993× | 0.984–0.999× | 0.98× | 2.30× | 0 / 0 |
| short-be16-exact | 0.979× | 1.000× | 1.000× | 0.948–1.010× | 1.03× | 0.85× | 0 / 0 |
| short-digits-exact | 0.981× | 1.022× | 0.998× | 0.979–1.018× | 0.98× | 1.42× | 0 / 0 |
| short-collisions-exact | 1.052× | 0.992× | 1.004× | 0.994–1.011× | 1.00× | 1.19× | 0 / 0 |
| equal-none-small-exact | 0.968× | 0.972× | 0.972× | 0.967–0.977× | 0.98× | 1.05× | 0 / 0 |
| equal-none-border-exact | 1.003× | 0.956× | 0.983× | 0.970–0.999× | 0.99× | 1.18× | 0 / 0 |
| equal-none-medium-exact | 0.981× | 0.975× | 0.980× | 0.978–0.989× | 1.00× | 1.20× | 0 / 0 |
| equal-none-longer-exact | 1.001× | 0.983× | 0.989× | 0.982–0.995× | 0.98× | 1.46× | 0 / 0 |
| equal-snappy-small-exact | 1.003× | 0.995× | 1.001× | 0.999–1.005× | 0.99× | 1.08× | 0 / 0 |
| equal-snappy-medium-exact | 0.977× | 0.946× | 0.950× | 0.945–0.998× | 0.97× | 1.17× | 0 / 0 |
| equal-snappy-longer-exact | 1.023× | 1.019× | 1.021× | 1.012–1.025× | 1.00× | 1.44× | 0 / 0 |
| large-4-exact | 1.012× | 1.010× | 1.012× | 0.994–1.024× | 1.00× | 0.80× | 0 / 0 |
| large-12-exact | 1.208× | 1.245× | 1.215× | 1.213–1.242× | 1.25× | 0.63× | 0 / 0 |
| large-17-exact | 1.154× | 1.189× | 1.169× | 1.165–1.173× | 1.19× | 0.61× | 0 / 0 |
| Q37 URL ranking | 0.996× | 1.006× | 1.000× | 0.998–1.004× | 1.00× | 2.06× | 0 / 0 |
| Q9 distinct users by region | 1.085× | 1.102× | 1.102× | 1.092–1.105× | 1.09× | 2.21× | 0 / 0 |
| Q11 distinct users by model | 1.025× | 1.060× | 1.034× | 1.018–1.053× | 1.03× | 2.37× | 0 / 0 |
| Q14 distinct users by phrase | 1.116× | 1.066× | 1.079× | 1.036–1.134× | 1.07× | 2.53× | 2 / 1 |
| Q38 Title ranking | 1.005× | 1.012× | 1.011× | 1.006–1.026× | 1.00× | 2.61× | 0 / 0 |
| pairs-runs | 1.009× | 1.029× | 1.029× | 0.991–1.033× | 1.01× | 2.21× | 0 / 0 |
| pairs-shuffled | 1.095× | 1.132× | 1.119× | 1.115–1.129× | 1.08× | 1.54× | 0 / 0 |
| self-many-group | 0.979× | 0.974× | 0.975× | 0.971–0.984× | 0.97× | 0.91× | 0 / 0 |

[fused48-a](fused48-a.csv) · [fused48-b](fused48-b.csv)
