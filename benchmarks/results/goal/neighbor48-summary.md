## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 40 measured rounds, 20 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 18 to 30 in A and 15 to 36 in B.

The 4 included queries from the expanded panel and the 39 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| neighbor-set | Panel cases | 0.982× | 1.94× | 0.935× | 1.63× | 1/4 |
| neighbor-set | Other inputs | 0.994× | 1.21× | 1.030× | 0.80× | 10/39 |
| neighbor-wide | Panel cases | 1.003× | 1.93× | 0.952× | 1.66× | 2/4 |
| neighbor-wide | Other inputs | 0.990× | 1.20× | 1.031× | 0.80× | 6/39 |
| neighbor-all | Panel cases | 0.990× | 1.95× | 0.962× | 1.68× | 1/4 |
| neighbor-all | Other inputs | 0.991× | 1.20× | 0.973× | 0.76× | 9/39 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 5-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### neighbor-set

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 0.948× | 0.990× | 0.984× | 0.961–0.994× | 0.99× | 1.66× | 1 / 2 |
| Q13 phrase ranking | 0.931× | 0.944× | 0.931× | 0.904–0.941× | 0.91× | 1.51× | 1 / 0 |
| phrases8 | 1.027× | 1.018× | 1.027× | 1.005–1.033× | 1.00× | 1.36× | 0 / 0 |
| top8 | 0.994× | 1.000× | 1.000× | 0.980–1.005× | 1.01× | 1.28× | 0 / 0 |
| exact-Title-8 | 1.000× | 1.038× | 1.021× | 0.979–1.056× | 1.04× | 1.46× | 0 / 0 |
| exact-URL-8 | 0.993× | 1.064× | 1.038× | 1.000–1.048× | 1.06× | 1.43× | 0 / 0 |
| exact-Referer-8 | 0.979× | 1.040× | 1.030× | 1.017–1.037× | 1.03× | 1.41× | 0 / 0 |
| exact-MobilePhoneModel-8 | 1.000× | 0.991× | 0.991× | 0.965–1.005× | 0.99× | 4.08× | 0 / 0 |
| self-hot-exact | 1.301× | 1.322× | 1.319× | 1.311–1.321× | 1.37× | 2.66× | 0 / 0 |
| self-hot-group | 0.978× | 0.993× | 0.989× | 0.976–0.993× | 0.99× | 1.40× | 0 / 0 |
| self-many-exact | 0.995× | 0.854× | 0.874× | 0.872–0.885× | 0.87× | 1.16× | 0 / 0 |
| self-many-group | 0.967× | 0.982× | 0.982× | 0.939–0.998× | 0.97× | 0.96× | 1 / 0 |
| self-spread-exact | 0.734× | 0.745× | 0.739× | 0.735–0.742× | 0.71× | 1.49× | 0 / 0 |
| self-spread-group | 0.960× | 0.945× | 0.952× | 0.938–0.957× | 0.97× | 1.46× | 0 / 0 |
| self-dict-exact | 1.002× | 1.027× | 1.019× | 1.013–1.024× | 0.99× | 2.12× | 0 / 0 |
| self-dict-group | 0.990× | 0.944× | 0.973× | 0.965–0.984× | 0.97× | 1.52× | 0 / 0 |
| short-collisions-exact | 1.012× | 1.027× | 1.024× | 1.002–1.027× | 1.03× | 1.00× | 0 / 0 |
| short-variable-exact | 1.034× | 1.032× | 1.032× | 1.000–1.043× | 1.03× | 1.19× | 0 / 0 |
| short-be3-exact | 1.027× | 1.062× | 1.031× | 1.026–1.048× | 1.01× | 2.10× | 0 / 0 |
| short-digits-exact | 1.015× | 0.949× | 0.985× | 0.971–1.013× | 0.99× | 1.44× | 0 / 0 |
| large-4-exact | 0.966× | 0.970× | 0.970× | 0.956–0.976× | 0.97× | 0.72× | 0 / 0 |
| large-17-group | 0.985× | 0.949× | 0.958× | 0.945–0.965× | 0.93× | 0.56× | 0 / 0 |
| large-27-exact | 0.994× | 0.990× | 0.992× | 0.988–0.995× | 0.99× | 0.42× | 0 / 0 |
| report-Q14-8 | 1.006× | 1.018× | 1.012× | 1.006–1.015× | 1.02× | 1.72× | 0 / 0 |
| report-Q15-8 | 0.971× | 0.960× | 0.964× | 0.952–0.994× | 0.98× | 1.20× | 0 / 0 |
| Q37 URL ranking | 1.018× | 1.002× | 1.014× | 1.013–1.014× | 0.99× | 2.11× | 0 / 0 |
| Q38 Title ranking | 1.000× | 0.995× | 1.000× | 0.989–1.008× | 0.99× | 2.67× | 0 / 0 |
| equal-none-small-exact | 0.994× | 0.964× | 0.994× | 0.990–1.003× | 0.97× | 1.02× | 0 / 0 |
| equal-none-small-group | 0.957× | 1.002× | 0.990× | 0.965–0.999× | 0.98× | 0.85× | 0 / 0 |
| equal-none-border-exact | 0.926× | 0.976× | 0.953× | 0.942–0.960× | 0.95× | 1.13× | 0 / 0 |
| equal-none-border-group | 1.012× | 1.027× | 1.015× | 1.011–1.028× | 1.04× | 0.84× | 0 / 0 |
| equal-none-medium-exact | 0.996× | 0.961× | 0.984× | 0.969–0.999× | 0.94× | 1.24× | 0 / 0 |
| equal-none-medium-group | 0.980× | 0.995× | 0.988× | 0.986–0.988× | 1.00× | 0.92× | 0 / 0 |
| equal-none-longer-exact | 0.967× | 1.029× | 0.981× | 0.970–0.999× | 0.99× | 1.41× | 0 / 0 |
| equal-none-longer-group | 0.999× | 0.999× | 0.999× | 0.992–1.004× | 1.00× | 1.23× | 0 / 0 |
| equal-snappy-small-exact | 1.000× | 0.969× | 0.994× | 0.988–0.998× | 1.03× | 1.05× | 0 / 0 |
| equal-snappy-small-group | 0.986× | 1.012× | 1.009× | 1.006–1.011× | 1.01× | 0.86× | 0 / 0 |
| equal-snappy-border-exact | 1.059× | 0.973× | 1.011× | 0.975–1.050× | 1.02× | 1.11× | 0 / 0 |
| equal-snappy-border-group | 1.000× | 0.994× | 0.999× | 0.996–1.001× | 1.02× | 0.79× | 0 / 0 |
| equal-snappy-medium-exact | 0.968× | 1.058× | 1.016× | 1.003–1.039× | 0.98× | 1.12× | 0 / 0 |
| equal-snappy-medium-group | 1.023× | 1.013× | 1.014× | 1.013–1.015× | 0.99× | 0.90× | 0 / 0 |
| equal-snappy-longer-exact | 0.977× | 1.002× | 0.992× | 0.984–0.997× | 0.98× | 1.39× | 0 / 0 |
| equal-snappy-longer-group | 0.995× | 1.001× | 0.995× | 0.994–1.008× | 1.00× | 1.15× | 0 / 0 |

### neighbor-wide

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 0.951× | 0.993× | 0.978× | 0.971–1.006× | 1.00× | 1.57× | 1 / 1 |
| Q13 phrase ranking | 1.016× | 1.032× | 1.021× | 1.017–1.045× | 1.03× | 1.54× | 1 / 1 |
| phrases8 | 1.019× | 1.022× | 1.022× | 1.016–1.023× | 1.00× | 1.42× | 0 / 0 |
| top8 | 0.970× | 1.029× | 1.008× | 0.995–1.020× | 1.00× | 1.24× | 0 / 0 |
| exact-Title-8 | 1.011× | 1.064× | 1.049× | 1.029–1.064× | 1.04× | 1.45× | 0 / 0 |
| exact-URL-8 | 0.987× | 0.933× | 0.970× | 0.960–0.984× | 1.02× | 1.36× | 0 / 0 |
| exact-Referer-8 | 1.040× | 1.073× | 1.055× | 1.043–1.079× | 1.04× | 1.45× | 0 / 0 |
| exact-MobilePhoneModel-8 | 1.002× | 0.963× | 0.983× | 0.966–0.992× | 0.98× | 3.95× | 0 / 0 |
| self-hot-exact | 0.962× | 0.951× | 0.954× | 0.948–0.955× | 0.95× | 1.95× | 0 / 0 |
| self-hot-group | 0.941× | 0.972× | 0.962× | 0.948–0.966× | 0.96× | 1.39× | 0 / 0 |
| self-many-exact | 0.997× | 0.947× | 0.972× | 0.955–0.980× | 0.94× | 1.20× | 0 / 0 |
| self-many-group | 0.954× | 0.968× | 0.956× | 0.944–0.989× | 0.96× | 0.96× | 1 / 0 |
| self-spread-exact | 0.922× | 0.951× | 0.939× | 0.937–0.941× | 0.93× | 1.89× | 0 / 0 |
| self-spread-group | 0.913× | 0.948× | 0.935× | 0.927–0.947× | 0.94× | 1.45× | 0 / 0 |
| self-dict-exact | 1.019× | 1.070× | 1.055× | 1.042–1.058× | 1.01× | 2.16× | 0 / 0 |
| self-dict-group | 1.012× | 0.983× | 0.989× | 0.981–0.997× | 1.00× | 1.53× | 0 / 0 |
| short-collisions-exact | 0.987× | 1.111× | 1.000× | 0.996–1.010× | 1.03× | 1.00× | 0 / 0 |
| short-variable-exact | 0.981× | 1.136× | 1.010× | 0.999–1.098× | 1.05× | 1.17× | 0 / 0 |
| short-be3-exact | 0.978× | 1.075× | 1.022× | 1.004–1.070× | 1.00× | 2.17× | 0 / 0 |
| short-digits-exact | 0.989× | 0.956× | 0.980× | 0.960–0.999× | 0.99× | 1.40× | 0 / 0 |
| large-4-exact | 0.966× | 0.998× | 0.991× | 0.988–0.998× | 1.01× | 0.74× | 0 / 0 |
| large-17-group | 0.986× | 0.987× | 0.986× | 0.979–0.994× | 0.98× | 0.55× | 0 / 0 |
| large-27-exact | 0.905× | 0.957× | 0.929× | 0.906–0.961× | 0.93× | 0.40× | 0 / 0 |
| report-Q14-8 | 1.003× | 1.016× | 1.010× | 1.004–1.022× | 1.03× | 1.70× | 0 / 0 |
| report-Q15-8 | 0.988× | 0.959× | 0.982× | 0.978–1.000× | 0.99× | 1.24× | 0 / 0 |
| Q37 URL ranking | 1.041× | 1.042× | 1.041× | 1.039–1.049× | 1.04× | 2.19× | 0 / 0 |
| Q38 Title ranking | 0.988× | 0.965× | 0.975× | 0.965–0.983× | 0.99× | 2.64× | 0 / 0 |
| equal-none-small-exact | 0.958× | 0.970× | 0.966× | 0.951–0.976× | 0.97× | 1.04× | 0 / 0 |
| equal-none-small-group | 0.972× | 0.997× | 0.990× | 0.982–0.995× | 1.00× | 0.85× | 0 / 0 |
| equal-none-border-exact | 0.957× | 0.955× | 0.956× | 0.948–0.963× | 0.93× | 1.12× | 0 / 0 |
| equal-none-border-group | 1.020× | 0.986× | 1.019× | 1.018–1.019× | 1.00× | 0.81× | 0 / 0 |
| equal-none-medium-exact | 0.984× | 0.974× | 0.977× | 0.970–0.978× | 0.97× | 1.23× | 0 / 0 |
| equal-none-medium-group | 0.990× | 1.004× | 0.999× | 0.994–1.008× | 0.99× | 0.92× | 0 / 0 |
| equal-none-longer-exact | 0.959× | 1.037× | 0.998× | 0.974–1.012× | 1.00× | 1.43× | 0 / 0 |
| equal-none-longer-group | 0.993× | 0.980× | 0.987× | 0.981–0.993× | 1.01× | 1.18× | 0 / 0 |
| equal-snappy-small-exact | 0.968× | 0.960× | 0.962× | 0.959–0.970× | 0.95× | 1.00× | 0 / 0 |
| equal-snappy-small-group | 0.943× | 1.021× | 0.995× | 0.990–1.021× | 0.99× | 0.85× | 0 / 0 |
| equal-snappy-border-exact | 1.017× | 1.024× | 1.021× | 1.012–1.028× | 1.04× | 1.14× | 0 / 0 |
| equal-snappy-border-group | 0.995× | 1.015× | 1.006× | 0.997–1.011× | 1.02× | 0.79× | 0 / 0 |
| equal-snappy-medium-exact | 1.082× | 0.993× | 1.004× | 0.996–1.021× | 1.02× | 1.13× | 0 / 0 |
| equal-snappy-medium-group | 0.979× | 0.995× | 0.985× | 0.981–0.991× | 1.00× | 0.89× | 0 / 0 |
| equal-snappy-longer-exact | 0.985× | 1.008× | 0.998× | 0.994–1.000× | 0.98× | 1.39× | 0 / 0 |
| equal-snappy-longer-group | 0.999× | 0.999× | 0.999× | 0.990–1.031× | 1.01× | 1.14× | 0 / 0 |

### neighbor-all

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 1.012× | 0.985× | 0.989× | 0.971–1.026× | 1.00× | 1.64× | 1 / 1 |
| Q13 phrase ranking | 0.950× | 1.006× | 0.973× | 0.948–0.995× | 0.98× | 1.60× | 1 / 0 |
| phrases8 | 1.001× | 1.009× | 1.005× | 0.999–1.011× | 0.99× | 1.37× | 0 / 0 |
| top8 | 1.061× | 1.065× | 1.064× | 1.056–1.072× | 1.03× | 1.31× | 0 / 0 |
| exact-Title-8 | 1.051× | 1.058× | 1.058× | 1.054–1.085× | 1.04× | 1.43× | 0 / 0 |
| exact-URL-8 | 0.936× | 1.015× | 0.997× | 0.958–1.011× | 1.01× | 1.38× | 0 / 0 |
| exact-Referer-8 | 1.053× | 1.009× | 1.042× | 1.034–1.050× | 1.04× | 1.40× | 0 / 0 |
| exact-MobilePhoneModel-8 | 1.048× | 0.991× | 1.004× | 1.003–1.041× | 0.98× | 4.15× | 0 / 0 |
| self-hot-exact | 1.316× | 1.301× | 1.301× | 1.298–1.315× | 1.32× | 2.72× | 0 / 0 |
| self-hot-group | 1.481× | 1.540× | 1.523× | 1.496–1.540× | 1.64× | 2.21× | 0 / 0 |
| self-many-exact | 0.913× | 0.870× | 0.888× | 0.858–0.890× | 0.87× | 1.19× | 0 / 0 |
| self-many-group | 0.914× | 0.922× | 0.919× | 0.907–0.921× | 0.91× | 0.87× | 1 / 0 |
| self-spread-exact | 0.707× | 0.704× | 0.705× | 0.704–0.707× | 0.70× | 1.42× | 0 / 0 |
| self-spread-group | 0.773× | 0.776× | 0.775× | 0.773–0.778× | 0.76× | 1.23× | 0 / 0 |
| self-dict-exact | 0.990× | 1.018× | 1.013× | 1.003–1.019× | 1.01× | 2.09× | 0 / 0 |
| self-dict-group | 1.061× | 0.962× | 0.985× | 0.966–1.021× | 1.04× | 1.52× | 0 / 0 |
| short-collisions-exact | 1.015× | 0.982× | 1.011× | 1.003–1.029× | 1.04× | 0.99× | 0 / 0 |
| short-variable-exact | 0.983× | 0.930× | 0.957× | 0.942–0.973× | 0.95× | 1.10× | 0 / 0 |
| short-be3-exact | 1.026× | 1.031× | 1.031× | 1.003–1.053× | 0.99× | 2.09× | 0 / 0 |
| short-digits-exact | 0.998× | 0.980× | 0.997× | 0.985–1.000× | 0.99× | 1.39× | 0 / 0 |
| large-4-exact | 0.977× | 0.970× | 0.972× | 0.971–0.973× | 0.98× | 0.72× | 0 / 0 |
| large-17-group | 0.944× | 0.960× | 0.950× | 0.943–0.966× | 0.95× | 0.55× | 0 / 0 |
| large-27-exact | 0.892× | 0.889× | 0.889× | 0.872–0.945× | 0.89× | 0.37× | 0 / 0 |
| report-Q14-8 | 1.013× | 1.010× | 1.010× | 1.004–1.016× | 0.99× | 1.74× | 0 / 0 |
| report-Q15-8 | 0.977× | 0.990× | 0.978× | 0.976–0.979× | 0.97× | 1.18× | 0 / 0 |
| Q37 URL ranking | 1.033× | 1.014× | 1.023× | 1.020–1.031× | 0.99× | 2.10× | 0 / 0 |
| Q38 Title ranking | 0.976× | 0.974× | 0.974× | 0.954–0.991× | 0.98× | 2.62× | 0 / 0 |
| equal-none-small-exact | 1.007× | 0.955× | 0.962× | 0.951–0.992× | 0.98× | 1.02× | 0 / 0 |
| equal-none-small-group | 0.971× | 1.004× | 0.980× | 0.976–1.012× | 1.00× | 0.85× | 0 / 0 |
| equal-none-border-exact | 0.947× | 1.011× | 0.980× | 0.978–0.989× | 1.00× | 1.14× | 0 / 0 |
| equal-none-border-group | 1.014× | 0.977× | 0.996× | 0.981–1.015× | 1.04× | 0.83× | 0 / 0 |
| equal-none-medium-exact | 1.009× | 0.968× | 0.987× | 0.972–1.005× | 0.97× | 1.25× | 0 / 0 |
| equal-none-medium-group | 0.991× | 1.040× | 1.021× | 0.999–1.034× | 1.02× | 0.94× | 0 / 0 |
| equal-none-longer-exact | 0.911× | 1.007× | 0.966× | 0.954–0.984× | 0.97× | 1.40× | 0 / 0 |
| equal-none-longer-group | 1.008× | 0.994× | 0.998× | 0.986–1.002× | 1.00× | 1.21× | 0 / 0 |
| equal-snappy-small-exact | 0.994× | 0.947× | 0.983× | 0.978–0.991× | 0.97× | 0.99× | 0 / 0 |
| equal-snappy-small-group | 1.001× | 0.988× | 0.992× | 0.990–1.005× | 0.99× | 0.84× | 0 / 0 |
| equal-snappy-border-exact | 1.017× | 1.016× | 1.017× | 1.003–1.029× | 0.99× | 1.17× | 0 / 0 |
| equal-snappy-border-group | 0.995× | 0.996× | 0.995× | 0.985–1.003× | 1.03× | 0.75× | 0 / 0 |
| equal-snappy-medium-exact | 1.044× | 0.994× | 1.018× | 1.000–1.035× | 1.02× | 1.14× | 0 / 0 |
| equal-snappy-medium-group | 1.000× | 1.008× | 1.006× | 0.999–1.012× | 0.99× | 0.88× | 0 / 0 |
| equal-snappy-longer-exact | 0.983× | 0.917× | 0.928× | 0.914–0.991× | 0.96× | 1.36× | 0 / 0 |
| equal-snappy-longer-group | 1.016× | 0.979× | 0.996× | 0.989–1.015× | 1.00× | 1.15× | 0 / 0 |

[neighbor48-a](neighbor48-a.csv) · [neighbor48-b](neighbor48-b.csv)
