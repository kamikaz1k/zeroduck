## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 40 measured rounds, 20 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 13 to 18 in A and 10 to 16 in B.

The 5 included queries from the expanded panel and the 26 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| exact-slim | Panel cases | 1.008× | 1.94× | 1.027× | 1.83× | 2/5 |
| exact-slim | Other inputs | 1.005× | 1.33× | 1.007× | 0.94× | 10/26 |
| exact-sign | Panel cases | 1.002× | 1.93× | 1.007× | 1.79× | 2/5 |
| exact-sign | Other inputs | 1.007× | 1.33× | 1.010× | 0.95× | 11/26 |
| exact-dense | Panel cases | 0.993× | 1.90× | 0.991× | 1.76× | 0/5 |
| exact-dense | Other inputs | 1.029× | 1.36× | 1.071× | 1.00× | 12/26 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 5-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### exact-slim

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 1.009× | 0.998× | 1.009× | 1.007–1.020× | 0.98× | 1.64× | 7 / 7 |
| Q13 phrase ranking | 1.015× | 1.060× | 1.031× | 1.021–1.039× | 1.02× | 1.62× | 0 / 0 |
| Q15 engine and phrase ranking | 0.975× | 0.917× | 0.957× | 0.936–0.968× | 0.95× | 1.61× | 1 / 0 |
| Q5 distinct users | 1.041× | 1.030× | 1.041× | 1.023–1.048× | 1.04× | 2.93× | 0 / 0 |
| phrases8 | 1.016× | 1.021× | 1.018× | 1.016–1.026× | 1.01× | 1.31× | 0 / 0 |
| top8 | 0.994× | 0.984× | 0.992× | 0.988–0.995× | 0.99× | 1.24× | 0 / 0 |
| exact-Title-8 | 0.968× | 0.974× | 0.974× | 0.948–0.988× | 0.97× | 1.36× | 0 / 0 |
| exact-URL-8 | 0.988× | 1.013× | 1.013× | 0.996–1.025× | 1.00× | 1.35× | 0 / 0 |
| exact-Referer-8 | 0.997× | 1.010× | 1.006× | 0.998–1.035× | 0.99× | 1.31× | 0 / 0 |
| exact-MobilePhoneModel-8 | 0.974× | 0.992× | 0.980× | 0.975–0.986× | 0.98× | 4.11× | 0 / 0 |
| self-hot-exact | 1.001× | 0.998× | 1.000× | 0.998–1.001× | 1.01× | 2.00× | 0 / 0 |
| self-many-exact | 0.975× | 0.974× | 0.975× | 0.972–0.977× | 0.99× | 1.26× | 0 / 0 |
| self-dict-exact | 1.003× | 1.013× | 1.011× | 0.999–1.018× | 0.99× | 2.16× | 0 / 0 |
| self-spread-exact | 0.995× | 0.998× | 0.997× | 0.994–0.998× | 1.00× | 2.04× | 0 / 0 |
| short-variable-exact | 0.982× | 1.028× | 1.005× | 1.000–1.016× | 1.01× | 1.21× | 0 / 0 |
| short-be2-exact | 0.978× | 1.012× | 0.995× | 0.985–1.009× | 1.01× | 2.30× | 0 / 0 |
| short-le3-exact | 1.036× | 1.008× | 1.021× | 1.010–1.025× | 1.02× | 2.35× | 0 / 0 |
| short-be16-exact | 1.046× | 1.027× | 1.036× | 1.014–1.047× | 1.04× | 0.87× | 0 / 0 |
| short-digits-exact | 0.957× | 1.002× | 0.971× | 0.962–0.987× | 1.00× | 1.43× | 0 / 0 |
| short-collisions-exact | 1.013× | 1.003× | 1.006× | 1.002–1.010× | 1.00× | 1.17× | 0 / 0 |
| equal-none-small-exact | 0.988× | 0.996× | 0.988× | 0.984–1.008× | 1.02× | 1.09× | 0 / 0 |
| equal-none-border-exact | 1.049× | 1.009× | 1.021× | 1.012–1.035× | 1.00× | 1.11× | 0 / 0 |
| equal-none-medium-exact | 1.004× | 1.019× | 1.013× | 1.001–1.023× | 1.03× | 1.23× | 0 / 0 |
| equal-none-longer-exact | 0.989× | 0.996× | 0.995× | 0.986–0.996× | 0.99× | 1.44× | 0 / 0 |
| equal-snappy-small-exact | 0.996× | 1.009× | 1.002× | 0.996–1.014× | 1.03× | 1.04× | 0 / 0 |
| equal-snappy-medium-exact | 1.007× | 0.990× | 0.995× | 0.989–1.018× | 1.01× | 1.20× | 0 / 0 |
| equal-snappy-longer-exact | 0.973× | 1.022× | 1.010× | 0.993–1.017× | 0.99× | 1.41× | 0 / 0 |
| large-4-exact | 1.020× | 1.019× | 1.019× | 1.004–1.025× | 1.01× | 0.79× | 0 / 0 |
| large-12-exact | 1.030× | 1.023× | 1.023× | 1.016–1.044× | 1.03× | 0.54× | 0 / 0 |
| large-17-exact | 1.084× | 1.032× | 1.068× | 1.061–1.098× | 1.07× | 0.57× | 0 / 0 |
| Q37 URL ranking | 0.992× | 1.012× | 1.005× | 0.997–1.010× | 1.00× | 2.17× | 0 / 0 |

### exact-sign

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 1.027× | 1.026× | 1.027× | 1.003–1.046× | 1.02× | 1.63× | 7 / 3 |
| Q13 phrase ranking | 0.995× | 1.002× | 0.999× | 0.997–1.001× | 1.00× | 1.57× | 0 / 0 |
| Q15 engine and phrase ranking | 0.942× | 1.020× | 0.965× | 0.947–0.983× | 0.97× | 1.66× | 1 / 1 |
| Q5 distinct users | 1.002× | 1.024× | 1.016× | 1.007–1.021× | 1.02× | 2.89× | 0 / 0 |
| phrases8 | 1.044× | 1.029× | 1.035× | 1.029–1.043× | 1.03× | 1.33× | 0 / 0 |
| top8 | 0.993× | 0.997× | 0.995× | 0.994–1.013× | 1.00× | 1.25× | 0 / 0 |
| exact-Title-8 | 0.999× | 0.987× | 0.987× | 0.985–0.992× | 0.97× | 1.42× | 0 / 0 |
| exact-URL-8 | 1.065× | 1.022× | 1.025× | 1.020–1.039× | 1.02× | 1.43× | 0 / 0 |
| exact-Referer-8 | 1.032× | 1.024× | 1.027× | 1.023–1.029× | 1.02× | 1.35× | 0 / 0 |
| exact-MobilePhoneModel-8 | 1.002× | 0.972× | 0.997× | 0.978–1.002× | 0.99× | 4.12× | 0 / 0 |
| self-hot-exact | 1.002× | 1.006× | 1.004× | 1.004–1.008× | 1.02× | 1.98× | 0 / 0 |
| self-many-exact | 0.992× | 0.985× | 0.989× | 0.983–0.993× | 1.00× | 1.25× | 0 / 0 |
| self-dict-exact | 0.978× | 0.976× | 0.978× | 0.976–0.985× | 0.99× | 2.09× | 0 / 0 |
| self-spread-exact | 0.998× | 1.000× | 1.000× | 0.998–1.003× | 1.00× | 2.03× | 0 / 0 |
| short-variable-exact | 1.038× | 1.010× | 1.022× | 1.000–1.036× | 1.00× | 1.25× | 0 / 0 |
| short-be2-exact | 1.000× | 1.039× | 1.032× | 1.027–1.037× | 0.99× | 2.37× | 0 / 0 |
| short-le3-exact | 1.017× | 1.033× | 1.029× | 1.007–1.034× | 1.00× | 2.32× | 0 / 0 |
| short-be16-exact | 1.043× | 1.052× | 1.046× | 1.035–1.062× | 1.06× | 0.88× | 0 / 0 |
| short-digits-exact | 0.939× | 0.992× | 0.968× | 0.954–0.986× | 0.97× | 1.42× | 0 / 0 |
| short-collisions-exact | 1.011× | 0.998× | 1.001× | 0.997–1.007× | 1.00× | 1.14× | 0 / 0 |
| equal-none-small-exact | 1.019× | 0.968× | 0.983× | 0.972–0.998× | 1.00× | 1.08× | 0 / 0 |
| equal-none-border-exact | 0.974× | 1.005× | 0.992× | 0.967–1.005× | 1.00× | 1.09× | 0 / 0 |
| equal-none-medium-exact | 1.055× | 1.022× | 1.026× | 1.021–1.045× | 1.07× | 1.24× | 0 / 0 |
| equal-none-longer-exact | 0.990× | 1.017× | 0.997× | 0.996–1.005× | 1.01× | 1.43× | 0 / 0 |
| equal-snappy-small-exact | 1.017× | 0.981× | 0.999× | 0.966–1.020× | 1.01× | 1.07× | 0 / 0 |
| equal-snappy-medium-exact | 1.024× | 1.011× | 1.016× | 1.006–1.038× | 1.03× | 1.22× | 0 / 0 |
| equal-snappy-longer-exact | 0.980× | 1.006× | 0.994× | 0.985–1.004× | 1.00× | 1.38× | 0 / 0 |
| large-4-exact | 1.039× | 1.031× | 1.036× | 1.034–1.042× | 1.01× | 0.78× | 0 / 0 |
| large-12-exact | 1.072× | 0.964× | 0.993× | 0.978–1.015× | 1.00× | 0.54× | 0 / 0 |
| large-17-exact | 0.980× | 1.023× | 1.018× | 1.007–1.036× | 1.02× | 0.51× | 0 / 0 |
| Q37 URL ranking | 0.991× | 1.016× | 1.004× | 0.996–1.012× | 1.00× | 2.21× | 0 / 0 |

### exact-dense

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 1.017× | 0.972× | 0.999× | 0.948–1.007× | 1.01× | 1.59× | 7 / 7 |
| Q13 phrase ranking | 0.995× | 1.021× | 1.002× | 0.996–1.009× | 1.00× | 1.56× | 0 / 0 |
| Q15 engine and phrase ranking | 0.981× | 0.953× | 0.968× | 0.956–0.986× | 0.96× | 1.61× | 1 / 0 |
| Q5 distinct users | 0.983× | 1.043× | 1.025× | 1.021–1.032× | 1.02× | 2.93× | 0 / 0 |
| phrases8 | 1.039× | 1.041× | 1.039× | 1.036–1.047× | 1.03× | 1.34× | 0 / 0 |
| top8 | 0.998× | 0.998× | 0.998× | 0.995–1.000× | 1.00× | 1.25× | 0 / 0 |
| exact-Title-8 | 1.022× | 0.985× | 0.996× | 0.990–1.001× | 1.02× | 1.42× | 0 / 0 |
| exact-URL-8 | 1.096× | 1.003× | 1.031× | 0.988–1.037× | 1.03× | 1.43× | 0 / 0 |
| exact-Referer-8 | 1.051× | 1.030× | 1.048× | 1.037–1.051× | 1.02× | 1.37× | 0 / 0 |
| exact-MobilePhoneModel-8 | 0.989× | 1.034× | 1.025× | 0.983–1.039× | 1.01× | 4.11× | 0 / 0 |
| self-hot-exact | 0.995× | 1.002× | 0.998× | 0.997–1.004× | 1.01× | 2.03× | 0 / 0 |
| self-many-exact | 1.100× | 1.076× | 1.098× | 1.091–1.100× | 1.11× | 1.40× | 0 / 0 |
| self-dict-exact | 1.024× | 1.000× | 1.011× | 1.004–1.020× | 1.00× | 2.19× | 0 / 0 |
| self-spread-exact | 1.002× | 1.007× | 1.003× | 1.002–1.009× | 1.00× | 2.03× | 0 / 0 |
| short-variable-exact | 0.979× | 1.056× | 0.999× | 0.982–1.044× | 0.99× | 1.16× | 0 / 0 |
| short-be2-exact | 1.036× | 1.041× | 1.036× | 1.035–1.046× | 1.03× | 2.50× | 0 / 0 |
| short-le3-exact | 0.965× | 1.065× | 1.028× | 1.011–1.038× | 1.02× | 2.33× | 0 / 0 |
| short-be16-exact | 1.030× | 0.996× | 0.998× | 0.985–1.010× | 1.05× | 0.86× | 0 / 0 |
| short-digits-exact | 0.951× | 1.014× | 0.983× | 0.966–0.992× | 1.00× | 1.47× | 0 / 0 |
| short-collisions-exact | 1.011× | 0.993× | 0.999× | 0.993–1.016× | 1.00× | 1.13× | 0 / 0 |
| equal-none-small-exact | 1.007× | 1.030× | 1.017× | 1.017–1.029× | 1.00× | 1.09× | 0 / 0 |
| equal-none-border-exact | 1.015× | 0.982× | 1.000× | 0.976–1.015× | 1.00× | 1.10× | 0 / 0 |
| equal-none-medium-exact | 0.989× | 1.043× | 1.014× | 0.990–1.027× | 1.01× | 1.20× | 0 / 0 |
| equal-none-longer-exact | 1.009× | 1.032× | 1.025× | 1.012–1.028× | 1.01× | 1.45× | 0 / 0 |
| equal-snappy-small-exact | 1.034× | 1.000× | 1.019× | 1.008–1.028× | 0.99× | 1.02× | 0 / 0 |
| equal-snappy-medium-exact | 1.008× | 1.023× | 1.017× | 1.006–1.025× | 1.00× | 1.21× | 0 / 0 |
| equal-snappy-longer-exact | 0.988× | 1.020× | 1.004× | 1.001–1.014× | 1.00× | 1.44× | 0 / 0 |
| large-4-exact | 1.142× | 1.132× | 1.133× | 1.129–1.140× | 1.08× | 0.89× | 0 / 0 |
| large-12-exact | 1.094× | 1.109× | 1.097× | 1.091–1.118× | 1.08× | 0.59× | 0 / 0 |
| large-17-exact | 1.189× | 1.132× | 1.162× | 1.144–1.170× | 1.13× | 0.60× | 0 / 0 |
| Q37 URL ranking | 0.960× | 0.987× | 0.972× | 0.969–0.981× | 0.98× | 2.15× | 0 / 0 |

[marker48-a](marker48-a.csv) · [marker48-b](marker48-b.csv)
