## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 40 measured rounds, 20 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 12 to 21 in A and 11 to 39 in B.

The 5 included queries from the expanded panel and the 26 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| exact-sign | Panel cases | 1.008× | 1.93× | 1.020× | 1.75× | 1/5 |
| exact-sign | Other inputs | 1.006× | 1.33× | 1.011× | 0.93× | 11/26 |
| publish-sign | Panel cases | 1.020× | 1.93× | 1.040× | 1.79× | 1/5 |
| publish-sign | Other inputs | 1.004× | 1.32× | 1.022× | 0.94× | 8/26 |
| publish-dense | Panel cases | 1.007× | 1.95× | 1.040× | 1.79× | 1/5 |
| publish-dense | Other inputs | 1.028× | 1.35× | 1.080× | 0.99× | 12/26 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 5-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### exact-sign

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 1.005× | 1.074× | 1.057× | 1.009–1.064× | 1.04× | 1.64× | 0 / 1 |
| Q13 phrase ranking | 1.037× | 0.996× | 1.010× | 0.993–1.035× | 1.02× | 1.68× | 3 / 2 |
| Q15 engine and phrase ranking | 0.997× | 0.973× | 0.977× | 0.948–1.023× | 0.97× | 1.55× | 1 / 4 |
| Q5 distinct users | 0.985× | 1.009× | 0.995× | 0.987–1.009× | 0.99× | 2.91× | 0 / 0 |
| phrases8 | 1.057× | 1.053× | 1.056× | 1.050–1.065× | 1.04× | 1.33× | 0 / 0 |
| top8 | 0.987× | 0.991× | 0.988× | 0.986–0.995× | 0.98× | 1.26× | 0 / 0 |
| exact-Title-8 | 1.050× | 1.035× | 1.042× | 1.037–1.051× | 1.02× | 1.46× | 0 / 0 |
| exact-URL-8 | 1.076× | 1.026× | 1.045× | 1.031–1.068× | 1.04× | 1.41× | 0 / 0 |
| exact-Referer-8 | 1.042× | 1.013× | 1.028× | 1.009–1.042× | 1.03× | 1.40× | 0 / 0 |
| exact-MobilePhoneModel-8 | 0.993× | 0.955× | 0.966× | 0.948–0.986× | 0.99× | 4.07× | 0 / 0 |
| self-hot-exact | 0.994× | 1.009× | 1.002× | 0.996–1.004× | 1.00× | 2.07× | 0 / 0 |
| self-many-exact | 1.048× | 1.026× | 1.026× | 1.022–1.031× | 1.03× | 1.32× | 0 / 0 |
| self-dict-exact | 0.989× | 0.983× | 0.985× | 0.983–0.986× | 0.99× | 2.19× | 0 / 0 |
| self-spread-exact | 1.002× | 0.996× | 0.998× | 0.997–0.998× | 1.00× | 2.11× | 0 / 0 |
| short-variable-exact | 0.998× | 0.961× | 0.970× | 0.955–0.988× | 1.00× | 1.10× | 0 / 0 |
| short-be2-exact | 1.013× | 1.062× | 1.031× | 1.026–1.045× | 1.01× | 2.38× | 0 / 0 |
| short-le3-exact | 0.971× | 0.962× | 0.971× | 0.947–0.977× | 1.01× | 2.19× | 0 / 0 |
| short-be16-exact | 1.037× | 1.006× | 1.014× | 1.013–1.021× | 1.01× | 0.87× | 0 / 0 |
| short-digits-exact | 0.977× | 0.989× | 0.977× | 0.975–0.988× | 1.01× | 1.44× | 0 / 0 |
| short-collisions-exact | 0.943× | 0.970× | 0.966× | 0.957–0.972× | 1.00× | 1.01× | 0 / 0 |
| equal-none-small-exact | 1.085× | 1.041× | 1.043× | 1.039–1.058× | 1.04× | 1.10× | 0 / 0 |
| equal-none-border-exact | 1.044× | 1.001× | 1.020× | 1.003–1.037× | 1.03× | 1.17× | 0 / 0 |
| equal-none-medium-exact | 1.088× | 0.981× | 1.014× | 0.988–1.026× | 1.01× | 1.25× | 0 / 0 |
| equal-none-longer-exact | 0.997× | 1.004× | 0.997× | 0.995–1.000× | 1.00× | 1.46× | 0 / 0 |
| equal-snappy-small-exact | 1.027× | 1.026× | 1.026× | 1.004–1.044× | 1.00× | 1.05× | 0 / 0 |
| equal-snappy-medium-exact | 0.987× | 0.926× | 0.969× | 0.955–0.981× | 0.99× | 1.19× | 0 / 0 |
| equal-snappy-longer-exact | 0.987× | 0.995× | 0.989× | 0.983–0.996× | 1.00× | 1.39× | 0 / 0 |
| large-4-exact | 1.028× | 0.998× | 1.015× | 0.986–1.024× | 1.03× | 0.77× | 0 / 0 |
| large-12-exact | 1.052× | 0.988× | 1.012× | 1.008–1.038× | 1.02× | 0.53× | 0 / 0 |
| large-17-exact | 1.023× | 1.026× | 1.023× | 1.022–1.028× | 1.02× | 0.53× | 0 / 0 |
| Q37 URL ranking | 0.984× | 1.003× | 1.001× | 0.971–1.005× | 0.98× | 2.15× | 0 / 0 |

### publish-sign

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 1.093× | 1.107× | 1.102× | 1.098–1.109× | 1.10× | 1.70× | 0 / 1 |
| Q13 phrase ranking | 0.980× | 1.066× | 1.009× | 0.957–1.028× | 1.01× | 1.55× | 3 / 4 |
| Q15 engine and phrase ranking | 1.047× | 0.983× | 1.024× | 0.995–1.050× | 1.01× | 1.61× | 1 / 1 |
| Q5 distinct users | 0.984× | 0.998× | 0.991× | 0.981–1.003× | 1.00× | 2.97× | 0 / 0 |
| phrases8 | 1.054× | 1.036× | 1.042× | 1.039–1.052× | 1.04× | 1.33× | 0 / 0 |
| top8 | 0.985× | 0.988× | 0.986× | 0.985–0.992× | 1.00× | 1.26× | 0 / 0 |
| exact-Title-8 | 1.035× | 1.039× | 1.039× | 1.018–1.040× | 1.02× | 1.41× | 0 / 0 |
| exact-URL-8 | 1.089× | 1.047× | 1.050× | 1.037–1.066× | 1.03× | 1.41× | 0 / 0 |
| exact-Referer-8 | 1.019× | 1.049× | 1.033× | 1.027–1.050× | 1.03× | 1.35× | 0 / 0 |
| exact-MobilePhoneModel-8 | 0.951× | 0.962× | 0.961× | 0.956–0.970× | 0.98× | 4.14× | 0 / 0 |
| self-hot-exact | 1.003× | 0.985× | 0.997× | 0.996–1.003× | 1.00× | 2.05× | 0 / 0 |
| self-many-exact | 1.060× | 1.037× | 1.038× | 1.031–1.087× | 1.06× | 1.40× | 0 / 0 |
| self-dict-exact | 1.022× | 1.012× | 1.012× | 1.006–1.026× | 1.01× | 2.28× | 0 / 0 |
| self-spread-exact | 0.994× | 0.991× | 0.993× | 0.987–0.994× | 1.00× | 2.04× | 0 / 0 |
| short-variable-exact | 0.965× | 1.004× | 0.993× | 0.966–1.006× | 0.99× | 1.12× | 0 / 0 |
| short-be2-exact | 0.964× | 1.058× | 0.993× | 0.972–1.018× | 0.99× | 2.37× | 0 / 0 |
| short-le3-exact | 0.992× | 1.024× | 1.014× | 1.011–1.014× | 1.00× | 2.30× | 0 / 0 |
| short-be16-exact | 0.720× | 1.040× | 1.008× | 0.992–1.021× | 0.99× | 0.81× | 0 / 0 |
| short-digits-exact | 0.971× | 0.989× | 0.985× | 0.975–0.987× | 1.01× | 1.41× | 0 / 0 |
| short-collisions-exact | 1.025× | 1.022× | 1.024× | 1.015–1.031× | 0.99× | 1.07× | 0 / 0 |
| equal-none-small-exact | 1.075× | 0.998× | 1.009× | 1.000–1.023× | 1.02× | 1.04× | 0 / 0 |
| equal-none-border-exact | 0.987× | 0.967× | 0.971× | 0.966–0.978× | 0.99× | 1.14× | 0 / 0 |
| equal-none-medium-exact | 1.002× | 0.961× | 0.971× | 0.962–0.990× | 0.99× | 1.20× | 0 / 0 |
| equal-none-longer-exact | 0.969× | 1.007× | 0.998× | 0.993–1.006× | 0.99× | 1.48× | 0 / 0 |
| equal-snappy-small-exact | 1.011× | 0.977× | 0.988× | 0.971–1.004× | 1.00× | 1.03× | 0 / 0 |
| equal-snappy-medium-exact | 1.022× | 0.972× | 1.001× | 0.997–1.016× | 1.00× | 1.21× | 0 / 0 |
| equal-snappy-longer-exact | 1.015× | 1.045× | 1.027× | 1.023–1.040× | 1.01× | 1.43× | 0 / 0 |
| large-4-exact | 0.959× | 0.952× | 0.959× | 0.941–0.981× | 1.00× | 0.76× | 0 / 0 |
| large-12-exact | 0.980× | 1.034× | 1.023× | 1.012–1.037× | 1.04× | 0.54× | 0 / 0 |
| large-17-exact | 0.999× | 1.015× | 1.003× | 0.998–1.021× | 1.01× | 0.51× | 0 / 0 |
| Q37 URL ranking | 0.990× | 0.972× | 0.979× | 0.974–0.980× | 0.98× | 2.12× | 0 / 0 |

### publish-dense

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 1.083× | 0.968× | 1.043× | 0.997–1.087× | 1.03× | 1.66× | 0 / 1 |
| Q13 phrase ranking | 0.975× | 1.021× | 1.002× | 0.983–1.016× | 1.00× | 1.63× | 3 / 4 |
| Q15 engine and phrase ranking | 1.028× | 0.943× | 0.992× | 0.968–0.999× | 0.99× | 1.63× | 1 / 3 |
| Q5 distinct users | 1.010× | 1.010× | 1.010× | 1.001–1.018× | 1.01× | 2.95× | 0 / 0 |
| phrases8 | 1.061× | 1.039× | 1.040× | 1.038–1.046× | 1.04× | 1.33× | 0 / 0 |
| top8 | 0.995× | 1.009× | 1.003× | 0.998–1.009× | 0.98× | 1.25× | 0 / 0 |
| exact-Title-8 | 1.009× | 1.024× | 1.021× | 1.021–1.027× | 1.02× | 1.44× | 0 / 0 |
| exact-URL-8 | 1.081× | 1.025× | 1.030× | 1.028–1.032× | 1.03× | 1.41× | 0 / 0 |
| exact-Referer-8 | 1.006× | 1.035× | 1.026× | 1.020–1.032× | 1.01× | 1.33× | 0 / 0 |
| exact-MobilePhoneModel-8 | 0.965× | 0.995× | 0.979× | 0.955–0.998× | 0.98× | 4.14× | 0 / 0 |
| self-hot-exact | 0.996× | 1.002× | 0.999× | 0.996–1.002× | 1.00× | 2.06× | 0 / 0 |
| self-many-exact | 1.176× | 1.129× | 1.160× | 1.149–1.162× | 1.15× | 1.50× | 0 / 0 |
| self-dict-exact | 0.960× | 0.996× | 0.977× | 0.969–0.987× | 1.00× | 2.18× | 0 / 0 |
| self-spread-exact | 1.011× | 1.000× | 1.000× | 0.999–1.007× | 1.00× | 2.06× | 0 / 0 |
| short-variable-exact | 1.020× | 1.000× | 1.005× | 0.987–1.030× | 1.01× | 1.16× | 0 / 0 |
| short-be2-exact | 1.020× | 1.011× | 1.011× | 1.007–1.025× | 1.00× | 2.41× | 0 / 0 |
| short-le3-exact | 1.038× | 1.016× | 1.018× | 1.015–1.044× | 1.02× | 2.27× | 0 / 0 |
| short-be16-exact | 0.934× | 1.026× | 1.018× | 1.001–1.027× | 1.00× | 0.83× | 0 / 0 |
| short-digits-exact | 0.991× | 0.974× | 0.985× | 0.979–0.988× | 1.00× | 1.44× | 0 / 0 |
| short-collisions-exact | 1.055× | 0.989× | 1.024× | 1.009–1.048× | 1.00× | 1.09× | 0 / 0 |
| equal-none-small-exact | 1.058× | 1.001× | 1.027× | 1.015–1.035× | 1.00× | 1.06× | 0 / 0 |
| equal-none-border-exact | 1.042× | 0.979× | 1.032× | 1.017–1.037× | 1.03× | 1.13× | 0 / 0 |
| equal-none-medium-exact | 1.084× | 0.986× | 1.007× | 0.998–1.016× | 1.01× | 1.23× | 0 / 0 |
| equal-none-longer-exact | 0.989× | 1.008× | 0.998× | 0.989–1.000× | 0.99× | 1.47× | 0 / 0 |
| equal-snappy-small-exact | 1.018× | 1.007× | 1.007× | 1.003–1.017× | 1.01× | 1.04× | 0 / 0 |
| equal-snappy-medium-exact | 1.001× | 0.968× | 0.975× | 0.971–0.980× | 0.99× | 1.21× | 0 / 0 |
| equal-snappy-longer-exact | 0.992× | 1.002× | 0.998× | 0.987–1.002× | 0.99× | 1.41× | 0 / 0 |
| large-4-exact | 1.130× | 1.156× | 1.150× | 1.137–1.159× | 1.11× | 0.89× | 0 / 0 |
| large-12-exact | 1.097× | 1.172× | 1.153× | 1.146–1.158× | 1.11× | 0.59× | 0 / 0 |
| large-17-exact | 1.089× | 1.130× | 1.110× | 1.094–1.124× | 1.09× | 0.57× | 0 / 0 |
| Q37 URL ranking | 1.013× | 0.977× | 0.989× | 0.977–0.997× | 0.96× | 2.14× | 0 / 0 |

[presence48-a](presence48-a.csv) · [presence48-b](presence48-b.csv)
