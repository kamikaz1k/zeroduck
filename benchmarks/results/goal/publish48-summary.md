## Paired diagnostics against v47 and DuckDB

Apple guest, local files. Each case includes 40 measured rounds, 20 per order. Both query order and the order of candidate readers reverse. The audit checks each call, executable, answer signature and resource record. Every engine occupies every position equally often. The previous engine is also balanced. One-minute Mac load ranged from 11 to 17 in A and 11 to 17 in B.

The 5 included queries from the expanded panel and the 30 additional inputs are reported separately. These subsets do not replace either release panel. Speedups above 1 favor the candidate. Geometric means give each included query equal weight. Summed ratios use each query’s median latency once.

| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |
|---|---|---:|---:|---:|---:|---:|
| publish-first | Panel cases | 1.006× | 1.93× | 1.005× | 1.76× | 1/5 |
| publish-first | Other inputs | 0.997× | 1.32× | 0.964× | 0.92× | 7/30 |
| exact-dense | Panel cases | 1.006× | 1.91× | 1.034× | 1.81× | 1/5 |
| exact-dense | Other inputs | 1.014× | 1.35× | 1.036× | 0.99× | 11/30 |
| publish-dense | Panel cases | 1.005× | 1.90× | 1.018× | 1.79× | 3/5 |
| publish-dense | Other inputs | 1.019× | 1.36× | 1.066× | 1.02× | 11/30 |

Each directional ratio compares the control and candidate in the same round. The range shows how much the pooled median changes when leaving out each complete 5-engine rotation in turn. This checks sensitivity to one rotation. All calls remain in the reported scores. CPU ratios use the guest cgroup. Read counts are calls with guest block reads for control and candidate. These counters do not capture host file traffic or host swap.

### publish-first

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 0.975× | 1.003× | 0.999× | 0.997–1.003× | 0.99× | 1.60× | 0 / 0 |
| Q13 phrase ranking | 0.995× | 1.059× | 1.000× | 0.997–1.002× | 1.01× | 1.63× | 1 / 0 |
| Q15 engine and phrase ranking | 0.993× | 1.076× | 1.008× | 0.976–1.016× | 1.00× | 1.61× | 1 / 0 |
| Q5 distinct users | 1.012× | 1.019× | 1.019× | 1.002–1.020× | 1.01× | 3.00× | 0 / 0 |
| phrases8 | 0.970× | 1.006× | 0.981× | 0.973–0.991× | 0.99× | 1.28× | 0 / 0 |
| top8 | 0.975× | 1.022× | 1.008× | 1.000–1.011× | 1.01× | 1.26× | 0 / 0 |
| exact-Title-8 | 1.011× | 1.016× | 1.014× | 1.005–1.014× | 1.02× | 1.41× | 0 / 0 |
| exact-URL-8 | 1.031× | 0.920× | 0.983× | 0.977–1.001× | 0.98× | 1.32× | 0 / 0 |
| exact-Referer-8 | 0.992× | 0.945× | 0.980× | 0.970–0.988× | 0.97× | 1.36× | 0 / 0 |
| exact-MobilePhoneModel-8 | 0.981× | 0.990× | 0.987× | 0.978–0.990× | 1.01× | 4.17× | 0 / 0 |
| self-hot-exact | 0.959× | 0.984× | 0.982× | 0.979–0.985× | 0.97× | 2.00× | 0 / 0 |
| self-many-exact | 1.022× | 0.994× | 1.011× | 1.000–1.023× | 1.01× | 1.24× | 0 / 0 |
| self-dict-exact | 1.021× | 1.027× | 1.027× | 1.026–1.029× | 0.99× | 2.13× | 0 / 0 |
| self-spread-exact | 1.010× | 1.007× | 1.010× | 1.007–1.011× | 1.01× | 2.09× | 0 / 0 |
| short-variable-exact | 1.002× | 0.980× | 0.989× | 0.984–0.997× | 0.98× | 1.09× | 0 / 0 |
| short-be2-exact | 1.035× | 1.004× | 1.018× | 1.010–1.031× | 0.99× | 2.35× | 0 / 0 |
| short-le3-exact | 0.987× | 0.963× | 0.980× | 0.967–0.989× | 0.99× | 2.25× | 0 / 0 |
| short-be16-exact | 0.992× | 0.960× | 0.981× | 0.967–0.987× | 0.98× | 0.84× | 0 / 0 |
| short-digits-exact | 0.994× | 0.999× | 0.998× | 0.990–1.001× | 1.03× | 1.44× | 0 / 0 |
| short-collisions-exact | 0.997× | 0.997× | 0.997× | 0.989–1.016× | 1.00× | 1.12× | 0 / 0 |
| equal-none-small-exact | 1.003× | 0.987× | 0.988× | 0.973–1.016× | 0.98× | 1.10× | 0 / 0 |
| equal-none-border-exact | 0.954× | 1.042× | 0.994× | 0.972–1.015× | 0.99× | 1.14× | 0 / 0 |
| equal-none-medium-exact | 1.007× | 1.001× | 1.003× | 0.992–1.012× | 1.00× | 1.30× | 0 / 0 |
| equal-none-longer-exact | 1.004× | 0.992× | 0.999× | 0.990–1.005× | 1.01× | 1.42× | 0 / 0 |
| equal-snappy-small-exact | 1.000× | 1.056× | 1.021× | 1.000–1.046× | 1.01× | 1.08× | 0 / 0 |
| equal-snappy-medium-exact | 0.958× | 0.964× | 0.960× | 0.956–0.966× | 0.98× | 1.14× | 0 / 0 |
| equal-snappy-longer-exact | 0.978× | 1.021× | 0.990× | 0.988–1.001× | 1.01× | 1.47× | 0 / 0 |
| large-4-exact | 1.040× | 0.997× | 1.012× | 1.003–1.020× | 1.01× | 0.80× | 0 / 0 |
| large-12-exact | 0.988× | 1.007× | 0.991× | 0.962–0.993× | 0.99× | 0.54× | 0 / 0 |
| large-17-exact | 1.000× | 0.963× | 0.984× | 0.968–0.994× | 0.99× | 0.52× | 0 / 0 |
| Q37 URL ranking | 0.995× | 1.005× | 1.003× | 1.000–1.007× | 1.02× | 2.11× | 0 / 0 |
| self-hot-group | 1.044× | 1.006× | 1.014× | 1.003–1.027× | 1.03× | 1.48× | 0 / 0 |
| self-spread-group | 1.014× | 0.998× | 1.006× | 0.999–1.013× | 1.01× | 1.54× | 0 / 0 |
| self-many-group | 0.988× | 1.011× | 1.002× | 0.994–1.004× | 1.00× | 0.93× | 0 / 0 |
| self-dict-group | 1.007× | 0.986× | 0.995× | 0.981–0.996× | 0.99× | 1.52× | 0 / 0 |

### exact-dense

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 1.021× | 1.082× | 1.039× | 1.032–1.043× | 1.04× | 1.66× | 0 / 0 |
| Q13 phrase ranking | 0.956× | 1.076× | 1.018× | 1.009–1.029× | 1.03× | 1.59× | 1 / 0 |
| Q15 engine and phrase ranking | 0.985× | 1.023× | 0.987× | 0.974–0.997× | 0.98× | 1.61× | 1 / 1 |
| Q5 distinct users | 0.998× | 0.990× | 0.993× | 0.989–0.997× | 0.99× | 2.92× | 0 / 0 |
| phrases8 | 1.031× | 1.036× | 1.036× | 1.025–1.040× | 1.03× | 1.33× | 0 / 0 |
| top8 | 0.977× | 1.002× | 0.990× | 0.984–0.994× | 1.00× | 1.27× | 0 / 0 |
| exact-Title-8 | 1.027× | 1.022× | 1.025× | 1.018–1.027× | 1.02× | 1.44× | 0 / 0 |
| exact-URL-8 | 1.024× | 0.980× | 1.011× | 1.009–1.019× | 1.02× | 1.36× | 0 / 0 |
| exact-Referer-8 | 1.039× | 1.020× | 1.026× | 1.021–1.034× | 1.01× | 1.40× | 0 / 0 |
| exact-MobilePhoneModel-8 | 0.917× | 1.021× | 0.972× | 0.944–1.005× | 0.98× | 4.07× | 0 / 0 |
| self-hot-exact | 0.972× | 0.998× | 0.995× | 0.993–1.000× | 1.00× | 2.01× | 0 / 0 |
| self-many-exact | 1.130× | 1.131× | 1.131× | 1.126–1.136× | 1.13× | 1.39× | 0 / 0 |
| self-dict-exact | 0.997× | 1.003× | 0.998× | 0.997–1.007× | 1.00× | 2.18× | 0 / 0 |
| self-spread-exact | 1.013× | 0.998× | 1.007× | 1.005–1.008× | 1.00× | 2.05× | 0 / 0 |
| short-variable-exact | 0.978× | 0.988× | 0.984× | 0.979–0.992× | 1.03× | 1.13× | 0 / 0 |
| short-be2-exact | 1.025× | 0.995× | 1.007× | 0.996–1.020× | 1.02× | 2.41× | 0 / 0 |
| short-le3-exact | 1.028× | 1.003× | 1.003× | 0.997–1.019× | 1.02× | 2.31× | 0 / 0 |
| short-be16-exact | 1.002× | 1.014× | 1.014× | 1.010–1.019× | 1.02× | 0.86× | 0 / 0 |
| short-digits-exact | 0.956× | 1.053× | 1.007× | 0.997–1.032× | 1.00× | 1.46× | 0 / 0 |
| short-collisions-exact | 1.031× | 0.992× | 1.009× | 1.008–1.011× | 0.99× | 1.14× | 0 / 0 |
| equal-none-small-exact | 0.969× | 0.984× | 0.978× | 0.972–0.995× | 0.99× | 1.05× | 0 / 0 |
| equal-none-border-exact | 0.965× | 1.030× | 0.992× | 0.981–0.999× | 1.01× | 1.16× | 0 / 0 |
| equal-none-medium-exact | 1.021× | 1.013× | 1.013× | 1.003–1.040× | 1.00× | 1.28× | 0 / 0 |
| equal-none-longer-exact | 0.996× | 1.000× | 0.999× | 0.995–1.001× | 1.02× | 1.45× | 0 / 0 |
| equal-snappy-small-exact | 1.020× | 1.002× | 1.014× | 0.998–1.035× | 0.99× | 1.07× | 0 / 0 |
| equal-snappy-medium-exact | 0.990× | 1.017× | 1.003× | 0.991–1.012× | 1.00× | 1.17× | 0 / 0 |
| equal-snappy-longer-exact | 0.988× | 1.053× | 1.023× | 1.018–1.033× | 1.03× | 1.46× | 0 / 0 |
| large-4-exact | 1.131× | 1.101× | 1.110× | 1.097–1.122× | 1.08× | 0.87× | 0 / 0 |
| large-12-exact | 1.066× | 1.100× | 1.078× | 1.075–1.092× | 1.05× | 0.59× | 0 / 0 |
| large-17-exact | 1.072× | 1.034× | 1.064× | 1.047–1.067× | 1.03× | 0.57× | 0 / 0 |
| Q37 URL ranking | 1.003× | 0.981× | 0.992× | 0.991–0.994× | 1.00× | 2.04× | 0 / 0 |
| self-hot-group | 0.983× | 0.979× | 0.982× | 0.980–0.984× | 0.98× | 1.43× | 0 / 0 |
| self-spread-group | 0.973× | 0.991× | 0.979× | 0.965–0.991× | 0.99× | 1.51× | 0 / 0 |
| self-many-group | 1.010× | 0.994× | 1.002× | 0.994–1.015× | 1.00× | 0.93× | 0 / 0 |
| self-dict-group | 1.002× | 0.970× | 0.985× | 0.968–0.992× | 0.98× | 1.52× | 0 / 0 |

### publish-dense

| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |
|---|---:|---:|---:|---|---:|---:|---:|
| Q6 distinct phrases | 1.001× | 1.038× | 1.023× | 1.009–1.029× | 1.01× | 1.66× | 0 / 0 |
| Q13 phrase ranking | 0.968× | 0.965× | 0.968× | 0.956–0.974× | 0.98× | 1.54× | 1 / 1 |
| Q15 engine and phrase ranking | 0.981× | 1.021× | 1.000× | 0.996–1.004× | 1.01× | 1.56× | 1 / 0 |
| Q5 distinct users | 1.003× | 1.049× | 1.021× | 1.018–1.045× | 1.01× | 3.02× | 0 / 0 |
| phrases8 | 1.051× | 1.040× | 1.045× | 1.042–1.049× | 1.04× | 1.36× | 0 / 0 |
| top8 | 0.960× | 0.988× | 0.979× | 0.965–0.985× | 0.99× | 1.24× | 0 / 0 |
| exact-Title-8 | 1.003× | 0.992× | 1.003× | 0.976–1.007× | 1.01× | 1.39× | 0 / 0 |
| exact-URL-8 | 1.025× | 1.029× | 1.029× | 1.021–1.031× | 1.03× | 1.38× | 0 / 0 |
| exact-Referer-8 | 1.057× | 1.013× | 1.032× | 1.025–1.040× | 1.02× | 1.42× | 0 / 0 |
| exact-MobilePhoneModel-8 | 1.001× | 1.071× | 1.011× | 1.001–1.018× | 1.03× | 4.19× | 0 / 0 |
| self-hot-exact | 0.837× | 0.996× | 0.983× | 0.966–0.994× | 0.97× | 2.02× | 0 / 0 |
| self-many-exact | 1.147× | 1.134× | 1.142× | 1.140–1.155× | 1.15× | 1.44× | 0 / 0 |
| self-dict-exact | 1.023× | 0.983× | 1.008× | 0.995–1.020× | 1.00× | 2.08× | 0 / 0 |
| self-spread-exact | 0.994× | 0.993× | 0.993× | 0.990–0.994× | 0.99× | 2.01× | 0 / 0 |
| short-variable-exact | 0.931× | 0.992× | 0.954× | 0.941–0.976× | 0.98× | 1.10× | 0 / 0 |
| short-be2-exact | 1.061× | 1.020× | 1.045× | 1.042–1.055× | 1.00× | 2.46× | 0 / 0 |
| short-le3-exact | 1.041× | 0.990× | 1.019× | 0.999–1.028× | 1.03× | 2.33× | 0 / 0 |
| short-be16-exact | 1.010× | 1.025× | 1.019× | 1.008–1.023× | 1.01× | 0.87× | 0 / 0 |
| short-digits-exact | 0.978× | 1.012× | 0.987× | 0.979–0.995× | 1.01× | 1.44× | 0 / 0 |
| short-collisions-exact | 1.017× | 0.999× | 1.006× | 0.991–1.016× | 1.00× | 1.16× | 0 / 0 |
| equal-none-small-exact | 0.984× | 1.024× | 0.991× | 0.989–0.993× | 1.00× | 1.09× | 0 / 0 |
| equal-none-border-exact | 0.977× | 1.003× | 0.979× | 0.977–0.993× | 1.00× | 1.16× | 0 / 0 |
| equal-none-medium-exact | 0.992× | 0.985× | 0.992× | 0.966–1.008× | 0.98× | 1.27× | 0 / 0 |
| equal-none-longer-exact | 1.020× | 0.975× | 1.002× | 0.998–1.013× | 1.01× | 1.44× | 0 / 0 |
| equal-snappy-small-exact | 0.991× | 1.003× | 0.992× | 0.989–1.002× | 1.00× | 1.06× | 0 / 0 |
| equal-snappy-medium-exact | 0.966× | 1.042× | 1.019× | 1.005–1.041× | 0.99× | 1.20× | 0 / 0 |
| equal-snappy-longer-exact | 0.980× | 1.048× | 1.010× | 0.986–1.038× | 1.03× | 1.45× | 0 / 0 |
| large-4-exact | 1.216× | 1.174× | 1.195× | 1.187–1.200× | 1.11× | 0.91× | 0 / 0 |
| large-12-exact | 1.156× | 1.133× | 1.146× | 1.132–1.158× | 1.09× | 0.63× | 0 / 0 |
| large-17-exact | 1.110× | 1.091× | 1.101× | 1.100–1.103× | 1.09× | 0.59× | 0 / 0 |
| Q37 URL ranking | 1.011× | 1.013× | 1.013× | 1.008–1.013× | 1.02× | 2.07× | 0 / 0 |
| self-hot-group | 1.002× | 1.008× | 1.002× | 0.997–1.008× | 1.00× | 1.45× | 0 / 0 |
| self-spread-group | 0.987× | 0.982× | 0.982× | 0.982–0.983× | 1.00× | 1.49× | 0 / 0 |
| self-many-group | 0.990× | 0.971× | 0.979× | 0.976–0.982× | 0.98× | 0.91× | 0 / 0 |
| self-dict-group | 0.996× | 0.946× | 0.971× | 0.968–0.979× | 0.97× | 1.49× | 0 / 0 |

[publish48-a](publish48-a.csv) · [publish48-b](publish48-b.csv)
